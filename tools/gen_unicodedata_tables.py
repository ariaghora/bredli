#!/usr/bin/env python3
"""Generate runtime/unicodedata_tables.h from the installed python3's unicodedata (CPython 3.15.3).

    python3 tools/gen_unicodedata_tables.py runtime/unicodedata_tables.h

Derives all Unicode property tables (current version and ucd_3_2_0), decompositions,
canonical compositions, 3.2.0 normalization corrections, algorithmic and word-compressed
character names, O(1) hash-bucket reverse lookup tables, and NameAliases / NamedSequences
(fetched from unicode.org for the exact unidata_version and verified 100% against python3's
unicodedata.lookup). Standard library only.
"""
from __future__ import annotations

import os
import sys
import unicodedata as ud
import urllib.request
from collections import Counter

MAX_CP = 0x110000
BLOCK_SHIFT = 7
BLOCK_SIZE = 1 << BLOCK_SHIFT
CHUNK_SHIFT = 11
CHUNK_SIZE = 1 << CHUNK_SHIFT
NAME_BLK_SHIFT = 4
NAME_BLK_SIZE = 1 << NAME_BLK_SHIFT
HASH_BUCKETS = 16384

# 90 safe printable ASCII chars (33..126 excluding '"', '\\', '?', '`') for token stream
ALPHABET = "".join(chr(c) for c in range(33, 127) if chr(c) not in ('"', "\\", "?", "`"))
assert len(ALPHABET) == 90

# Token encoding parameters over ALPHABET (90 chars):
#   0..43      : 1-byte token (44 most frequent words)
#   44..87     : 2-byte token (44 * 90 = 3960 words, IDs 44..4003)
#   88..89     : 3-byte token (2 * 90 * 90 = 16200 words, IDs 4004..20203)
TOK_N1 = 44
TOK_N2_LEADS = 44
TOK_N2_CAP = TOK_N2_LEADS * 90
TOK_N3_LEADS = 90 - TOK_N1 - TOK_N2_LEADS
TOK_MAX_WORDS = TOK_N1 + TOK_N2_CAP + TOK_N3_LEADS * 90 * 90

ALGO_HEX_PREFIXES = [
    "CJK UNIFIED IDEOGRAPH-",
    "CJK COMPATIBILITY IDEOGRAPH-",
    "TANGUT IDEOGRAPH-",
    "KHITAN SMALL SCRIPT CHARACTER-",
    "NUSHU CHARACTER-",
    "EGYPTIAN HIEROGLYPH-",
]

HANGUL_PREFIX = "HANGUL SYLLABLE "


def fnv1a_32(s: str) -> int:
    h = 0x811C9DC5
    for b in s.encode("ascii"):
        h ^= b
        h = (h * 0x01000193) & 0xFFFFFFFF
    return h


def c_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def emit_u16_array(f, name: str, vals: list[int], per_line: int = 24) -> None:
    f.write(f"static const uint16_t {name}[{len(vals)}] = {{\n")
    for i in range(0, len(vals), per_line):
        f.write("    " + ",".join(str(v) for v in vals[i:i + per_line]) + ",\n")
    f.write("};\n\n")


def emit_u32_array(f, name: str, vals: list[int], per_line: int = 16, as_hex: bool = True) -> None:
    f.write(f"static const uint32_t {name}[{len(vals)}] = {{\n")
    for i in range(0, len(vals), per_line):
        if as_hex:
            f.write("    " + ",".join(f"0x{v:X}u" for v in vals[i:i + per_line]) + ",\n")
        else:
            f.write("    " + ",".join(f"{v}u" for v in vals[i:i + per_line]) + ",\n")
    f.write("};\n\n")


def emit_chunks(f, name: str, data: str) -> None:
    chunks = [data[i:i + CHUNK_SIZE] for i in range(0, len(data), CHUNK_SIZE)]
    f.write(f"static const char *const {name}[{len(chunks)}] = {{\n")
    for ch in chunks:
        # Double-check no unsafe chars or trigraphs
        assert '"' not in ch and "\\" not in ch and "?" not in ch
        f.write(f'    "{ch}",\n')
    f.write("};\n\n")


def encode_word_id(wid: int) -> str:
    if wid < TOK_N1:
        return ALPHABET[wid]
    wid -= TOK_N1
    if wid < TOK_N2_CAP:
        return ALPHABET[TOK_N1 + (wid // 90)] + ALPHABET[wid % 90]
    wid -= TOK_N2_CAP
    lead = wid // 8100
    rem = wid % 8100
    return ALPHABET[TOK_N1 + TOK_N2_LEADS + lead] + ALPHABET[rem // 90] + ALPHABET[rem % 90]


def fetch_ucd_file(ver: str, fname: str, ucd_dir: str | None) -> str:
    if ucd_dir is not None:
        local = os.path.join(ucd_dir, fname)
        if os.path.isfile(local):
            with open(local, "r", encoding="utf-8") as fp:
                return fp.read()
    url = f"https://www.unicode.org/Public/{ver}/ucd/{fname}"
    with urllib.request.urlopen(url, timeout=30) as resp:
        return resp.read().decode("utf-8")


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("usage: gen_unicodedata_tables.py OUT_HEADER [UCD_DIR]")
    out_path = sys.argv[1]
    ucd_dir = sys.argv[2] if len(sys.argv) >= 3 else None

    u3 = ud.ucd_3_2_0
    ver_cur = ud.unidata_version
    ver_320 = u3.unidata_version

    # 1. Property tables for both current and 3.2.0
    cats_set: set[str] = set()
    bidis_set: set[str] = set()
    eaws_set: set[str] = set()
    nums_set: set[float] = set()

    raw_cur: list[tuple] = []
    raw_320: list[tuple] = []
    for cp in range(MAX_CP):
        ch = chr(cp)
        r1 = (
            ud.category(ch), ud.bidirectional(ch), ud.combining(ch), ud.east_asian_width(ch),
            ud.mirrored(ch), ud.decimal(ch, -1), ud.digit(ch, -1), ud.numeric(ch, None),
        )
        r3 = (
            u3.category(ch), u3.bidirectional(ch), u3.combining(ch), u3.east_asian_width(ch),
            u3.mirrored(ch), u3.decimal(ch, -1), u3.digit(ch, -1), u3.numeric(ch, None),
        )
        raw_cur.append(r1)
        raw_320.append(r3)
        cats_set.add(r1[0]); cats_set.add(r3[0])
        bidis_set.add(r1[1]); bidis_set.add(r3[1])
        eaws_set.add(r1[3]); eaws_set.add(r3[3])
        if r1[7] is not None:
            nums_set.add(r1[7])
        if r3[7] is not None:
            nums_set.add(r3[7])

    cats = sorted(cats_set)
    cat2i = {c: i for i, c in enumerate(cats)}
    bidis = sorted(bidis_set)  # "" sorts first -> index 0
    assert bidis[0] == ""
    bidi2i = {b: i for i, b in enumerate(bidis)}
    eaws = sorted(eaws_set)
    eaw2i = {e: i for i, e in enumerate(eaws)}
    nums = sorted(nums_set)
    num2i = {v: i + 1 for i, v in enumerate(nums)}

    rec2i: dict[tuple, int] = {}
    recs: list[tuple[int, int, int, int, int, int, int, int]] = []

    def intern_rec(r: tuple) -> int:
        key = (
            cat2i[r[0]], bidi2i[r[1]], r[2], eaw2i[r[3]],
            r[4], r[5], r[6], 0 if r[7] is None else num2i[r[7]],
        )
        idx = rec2i.get(key)
        if idx is None:
            idx = len(recs)
            rec2i[key] = idx
            recs.append(key)
        return idx

    ids_cur = [intern_rec(r) for r in raw_cur]
    ids_320 = [intern_rec(r) for r in raw_320]

    blocks_map: dict[tuple[int, ...], int] = {}
    idx2: list[int] = []

    def compress_blocks(ids: list[int]) -> list[int]:
        idx1: list[int] = []
        for start in range(0, MAX_CP, BLOCK_SIZE):
            blk = tuple(ids[start:start + BLOCK_SIZE])
            bi = blocks_map.get(blk)
            if bi is None:
                bi = len(blocks_map)
                blocks_map[blk] = bi
                idx2.extend(blk)
            idx1.append(bi)
        return idx1

    idx1_cur = compress_blocks(ids_cur)
    idx1_320 = compress_blocks(ids_320)

    # 2. Decompositions & 3.2.0 NormalizationCorrections
    prefixes_set: set[str] = set()
    decomps_raw: list[tuple[int, str, list[int]]] = []
    for cp in range(MAX_CP):
        dc = ud.decomposition(chr(cp))
        if not dc:
            continue
        parts = dc.split()
        if parts[0].startswith("<"):
            pfx = parts[0]
            cps = [int(x, 16) for x in parts[1:]]
        else:
            pfx = ""
            cps = [int(x, 16) for x in parts]
        assert 1 <= len(cps) <= 18
        if pfx:
            prefixes_set.add(pfx)
        decomps_raw.append((cp, pfx, cps))
        # Verify 3.2.0 parity invariant: decomposition matches iff u3.cat != Cn
        d3 = u3.decomposition(chr(cp))
        if u3.category(chr(cp)) == "Cn":
            assert d3 == "", f"unexpected 3.2 decomp for Cn {cp:#x}"
        else:
            assert d3 == dc, f"decomp mismatch for {cp:#x}: {dc!r} vs {d3!r}"

    decomp_prefixes = [""] + sorted(prefixes_set)
    pfx2i = {p: i for i, p in enumerate(decomp_prefixes)}

    decomp_cp: list[int] = []
    decomp_meta: list[int] = []
    decomp_pool: list[int] = []
    for cp, pfx, cps in decomps_raw:
        off = len(decomp_pool)
        assert off < (1 << 22)
        decomp_pool.extend(cps)
        decomp_cp.append(cp)
        decomp_meta.append((off << 10) | (len(cps) << 5) | pfx2i[pfx])

    # Collect 3.2.0 normalization corrections (where u3.normalize('NFD', ch) != ud.normalize('NFD', ch) and u3.cat != Cn)
    norm_corr_320: list[tuple[int, int]] = []
    for cp in range(MAX_CP):
        ch = chr(cp)
        if u3.category(ch) == "Cn":
            continue
        n1 = ud.normalize("NFD", ch)
        n3 = u3.normalize("NFD", ch)
        if n1 != n3:
            assert len(n3) == 1, f"multi-char 3.2 norm corr at {cp:#x}: {n3!r}"
            norm_corr_320.append((cp, ord(n3)))

    # 3. Canonical composition pairs
    comps: list[tuple[int, int, int]] = []
    for cp, pfx, cps in decomps_raw:
        if pfx == "" and len(cps) == 2:
            a, b = cps
            nfc = ud.normalize("NFC", chr(a) + chr(b))
            if len(nfc) == 1 and ord(nfc) == cp:
                comps.append((a, b, cp))
                # Verify 3.2.0 invariant
                nfc3 = u3.normalize("NFC", chr(a) + chr(b))
                if u3.category(chr(cp)) == "Cn":
                    assert nfc3 != chr(cp), f"unexpected 3.2 comp for Cn {cp:#x}"
                else:
                    assert nfc3 == chr(cp), f"missing 3.2 comp for {cp:#x}"
    comps.sort(key=lambda t: (t[0], t[1]))

    # 4. Character names: algorithmic ranges + word-compressed table + O(1) hash buckets
    algo_cps: dict[int, list[int]] = {i: [] for i in range(len(ALGO_HEX_PREFIXES))}
    named_entries: list[tuple[int, str]] = []
    for cp in range(MAX_CP):
        ch = chr(cp)
        n = ud.name(ch, None)
        n3 = u3.name(ch, None)
        if u3.category(ch) == "Cn":
            assert n3 is None
        else:
            assert n3 == n, f"name mismatch in 3.2 for {cp:#x}: {n!r} vs {n3!r}"
        if n is None:
            continue
        if 0xAC00 <= cp <= 0xD7A3 and n.startswith(HANGUL_PREFIX):
            continue
        matched_algo = False
        for pi, pfx in enumerate(ALGO_HEX_PREFIXES):
            if n == f"{pfx}{cp:04X}":
                algo_cps[pi].append(cp)
                matched_algo = True
                break
        if not matched_algo:
            named_entries.append((cp, n))

    algo_ranges: list[tuple[int, int, int]] = []
    for pi, cps in algo_cps.items():
        for c in cps:
            if not algo_ranges or algo_ranges[-1][2] != pi or c != algo_ranges[-1][1] + 1:
                algo_ranges.append((c, c, pi))
            else:
                lo, _, _ = algo_ranges[-1]
                algo_ranges[-1] = (lo, c, pi)
    algo_ranges.sort(key=lambda t: t[0])

    # Word frequency dictionary
    word_freq: Counter[str] = Counter()
    for _, name in named_entries:
        for w in name.split(" "):
            word_freq[w] += 1
    words = [w for w, _ in word_freq.most_common()]
    assert len(words) <= TOK_MAX_WORDS
    w2id = {w: i for i, w in enumerate(words)}

    word_buf_parts: list[str] = []
    word_offs: list[int] = []
    cur_off = 0
    for w in words:
        assert " " not in w and '"' not in w and "\\" not in w and "?" not in w
        word_offs.append(cur_off)
        word_buf_parts.append(w)
        word_buf_parts.append(" ")
        cur_off += len(w) + 1
    word_stream = "".join(word_buf_parts)

    name_cps: list[int] = []
    name_blk_offs: list[int] = []
    name_buf_parts: list[str] = []
    cur_noff = 0
    for idx, (cp, name) in enumerate(named_entries):
        if (idx & (NAME_BLK_SIZE - 1)) == 0:
            name_blk_offs.append(cur_noff)
        enc = "".join(encode_word_id(w2id[w]) for w in name.split(" ")) + " "
        name_buf_parts.append(enc)
        cur_noff += len(enc)
        name_cps.append(cp)
    name_stream = "".join(name_buf_parts)

    # Reverse-lookup hash buckets
    assert len(named_entries) < 65535
    buckets: list[list[int]] = [[] for _ in range(HASH_BUCKETS)]
    for idx, (_, name) in enumerate(named_entries):
        b = fnv1a_32(name) & (HASH_BUCKETS - 1)
        buckets[b].append(idx)
    hstart: list[int] = []
    horder: list[int] = []
    for b in range(HASH_BUCKETS):
        hstart.append(len(horder))
        horder.extend(buckets[b])
    hstart.append(len(horder))

    # 5. NameAliases & NamedSequences (verified 100% against python3's unicodedata.lookup)
    na_text = fetch_ucd_file(ver_cur, "NameAliases.txt", ucd_dir)
    aliases: list[tuple[str, int]] = []
    for line in na_text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        cp_hex, aname, _kind = [x.strip() for x in line.split(";")]
        cp = int(cp_hex, 16)
        assert ud.lookup(aname) == chr(cp), f"alias mismatch for {aname!r}"
        aliases.append((aname.upper(), cp))
    aliases.sort(key=lambda t: t[0])

    ns_text = fetch_ucd_file(ver_cur, "NamedSequences.txt", ucd_dir)
    named_seqs: list[tuple[str, list[int]]] = []
    for line in ns_text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        sname, cps_str = [x.strip() for x in line.split(";")]
        cps = [int(x, 16) for x in cps_str.split()]
        assert 1 <= len(cps) <= 4
        assert ud.lookup(sname) == "".join(chr(c) for c in cps), f"seq mismatch for {sname!r}"
        named_seqs.append((sname.upper(), cps))
    named_seqs.sort(key=lambda t: t[0])

    # Token decoder table (128 entries, -1 = invalid)
    tok_dec = [-1] * 128
    for i, ch in enumerate(ALPHABET):
        tok_dec[ord(ch)] = i

    # Emit C11 header
    with open(out_path, "w", encoding="ascii", newline="\n") as f:
        f.write("/* GENERATED by tools/gen_unicodedata_tables.py: do not edit.\n")
        f.write(f" * Source: python {sys.version.split()[0]}, unicodedata {ver_cur} / {ver_320} */\n")
        f.write("#ifndef RT_UNICODEDATA_TABLES_H\n#define RT_UNICODEDATA_TABLES_H\n#include <stdint.h>\n\n")
        f.write(f'#define UD_UNIDATA_VERSION "{ver_cur}"\n')
        f.write(f'#define UD_UCD_320_VERSION "{ver_320}"\n')
        f.write(f"#define UD_CAT_CN {cat2i['Cn']}u\n")
        f.write(f"#define UD_BLOCK_SHIFT {BLOCK_SHIFT}u\n")
        f.write(f"#define UD_BLOCK_MASK {BLOCK_SIZE - 1}u\n")
        f.write(f"#define UD_CHUNK_SHIFT {CHUNK_SHIFT}u\n")
        f.write(f"#define UD_CHUNK_MASK {CHUNK_SIZE - 1}u\n")
        f.write(f"#define UD_NAME_BLK_SHIFT {NAME_BLK_SHIFT}u\n")
        f.write(f"#define UD_NAME_BLK_MASK {NAME_BLK_SIZE - 1}u\n")
        f.write(f"#define UD_TOK_N1 {TOK_N1}\n")
        f.write(f"#define UD_TOK_N2_LEADS {TOK_N2_LEADS}\n")
        f.write(f"#define UD_TOK_N2_CAP {TOK_N2_CAP}\n")
        f.write(f"#define UD_HASH_BUCKETS {HASH_BUCKETS}u\n")
        f.write(f"#define UD_HASH_MASK {HASH_BUCKETS - 1}u\n\n")

        f.write("typedef struct {\n")
        f.write("    uint8_t cat, bidi, combining, eaw, mirrored;\n")
        f.write("    int8_t decimal, digit;\n")
        f.write("    uint8_t num_idx;\n")
        f.write("} ud_prop_rec;\n\n")

        f.write(f"static const char *const ud_cat_names[{len(cats)}] = {{\n    ")
        f.write(",".join(f'"{c}"' for c in cats) + "\n};\n\n")

        f.write(f"static const char *const ud_bidi_names[{len(bidis)}] = {{\n    ")
        f.write(",".join(f'"{b}"' for b in bidis) + "\n};\n\n")

        f.write(f"static const char *const ud_eaw_names[{len(eaws)}] = {{\n    ")
        f.write(",".join(f'"{e}"' for e in eaws) + "\n};\n\n")

        f.write(f"static const double ud_numeric_vals[{len(nums)}] = {{\n")
        for i in range(0, len(nums), 8):
            f.write("    " + ",".join(repr(v) for v in nums[i:i + 8]) + ",\n")
        f.write("};\n\n")

        f.write(f"static const ud_prop_rec ud_prop_recs[{len(recs)}] = {{\n")
        for i in range(0, len(recs), 4):
            row = ",".join("{" + ",".join(str(x) for x in r) + "}" for r in recs[i:i + 4])
            f.write("    " + row + ",\n")
        f.write("};\n\n")

        emit_u16_array(f, "ud_prop_idx1_cur", idx1_cur)
        emit_u16_array(f, "ud_prop_idx1_320", idx1_320)
        emit_u16_array(f, "ud_prop_idx2", idx2)

        f.write(f"static const char *const ud_decomp_prefixes[{len(decomp_prefixes)}] = {{\n    ")
        f.write(",".join(f'"{p}"' for p in decomp_prefixes) + "\n};\n\n")

        f.write(f"#define UD_DECOMP_N {len(decomp_cp)}u\n")
        emit_u32_array(f, "ud_decomp_cp", decomp_cp)
        emit_u32_array(f, "ud_decomp_meta", decomp_meta, as_hex=False)
        emit_u32_array(f, "ud_decomp_pool", decomp_pool)

        f.write("typedef struct { uint32_t cp; uint32_t target; } ud_norm_corr;\n")
        f.write(f"static const ud_norm_corr ud_norm_corr_320[{len(norm_corr_320)}] = {{\n")
        for cp, tgt in norm_corr_320:
            f.write(f"    {{0x{cp:X}u,0x{tgt:X}u}},\n")
        f.write("};\n")
        f.write(f"#define UD_NORM_CORR_320_N {len(norm_corr_320)}u\n\n")

        f.write("typedef struct { uint32_t a; uint32_t b; uint32_t cp; } ud_comp_entry;\n")
        f.write(f"static const ud_comp_entry ud_comp_tab[{len(comps)}] = {{\n")
        for i in range(0, len(comps), 4):
            row = ",".join(f"{{0x{a:X}u,0x{b:X}u,0x{c:X}u}}" for a, b, c in comps[i:i + 4])
            f.write("    " + row + ",\n")
        f.write("};\n")
        f.write(f"#define UD_COMP_N {len(comps)}u\n\n")

        f.write(f"static const char *const ud_algo_prefixes[{len(ALGO_HEX_PREFIXES)}] = {{\n")
        for p in ALGO_HEX_PREFIXES:
            f.write(f'    "{p}",\n')
        f.write("};\n")
        f.write(f"#define UD_ALGO_PREFIX_N {len(ALGO_HEX_PREFIXES)}u\n\n")

        f.write("typedef struct { uint32_t lo; uint32_t hi; uint8_t pfx; } ud_algo_range;\n")
        f.write(f"static const ud_algo_range ud_algo_ranges[{len(algo_ranges)}] = {{\n")
        for lo, hi, pi in algo_ranges:
            f.write(f"    {{0x{lo:X}u,0x{hi:X}u,{pi}u}},\n")
        f.write("};\n")
        f.write(f"#define UD_ALGO_RANGE_N {len(algo_ranges)}u\n\n")

        f.write("static const int8_t ud_tok_dec[128] = {\n")
        for i in range(0, 128, 16):
            f.write("    " + ",".join(str(v) for v in tok_dec[i:i + 16]) + ",\n")
        f.write("};\n\n")

        f.write(f"#define UD_WORD_N {len(words)}u\n")
        emit_chunks(f, "ud_word_chunks", word_stream)
        emit_u32_array(f, "ud_word_off", word_offs, per_line=20, as_hex=False)

        f.write(f"#define UD_NAME_N {len(name_cps)}u\n")
        emit_chunks(f, "ud_name_chunks", name_stream)
        emit_u32_array(f, "ud_name_blk_off", name_blk_offs, per_line=20, as_hex=False)
        emit_u32_array(f, "ud_name_cp", name_cps)

        emit_u16_array(f, "ud_hstart", hstart)
        emit_u16_array(f, "ud_horder", horder)

        f.write("typedef struct { const char *name; uint32_t cp; } ud_alias_entry;\n")
        f.write(f"static const ud_alias_entry ud_aliases[{len(aliases)}] = {{\n")
        for aname, cp in aliases:
            f.write(f'    {{"{c_escape(aname)}",0x{cp:X}u}},\n')
        f.write("};\n")
        f.write(f"#define UD_ALIAS_N {len(aliases)}u\n\n")

        f.write("typedef struct { const char *name; uint8_t len; uint32_t cps[4]; } ud_seq_entry;\n")
        f.write(f"static const ud_seq_entry ud_named_seqs[{len(named_seqs)}] = {{\n")
        for sname, cps in named_seqs:
            padded = (cps + [0, 0, 0, 0])[:4]
            f.write(
                f'    {{"{c_escape(sname)}",{len(cps)}u,'
                f'{{0x{padded[0]:X}u,0x{padded[1]:X}u,0x{padded[2]:X}u,0x{padded[3]:X}u}}}},\n'
            )
        f.write("};\n")
        f.write(f"#define UD_SEQ_N {len(named_seqs)}u\n\n")

        f.write("#endif\n")

    sz = os.path.getsize(out_path)
    print(
        f"Generated {out_path}: {sz:,} bytes ({sz / 1024:.1f} KB) | "
        f"recs={len(recs)} blocks={len(blocks_map)} decomps={len(decomp_cp)} "
        f"comps={len(comps)} names={len(name_cps)} words={len(words)} "
        f"aliases={len(aliases)} seqs={len(named_seqs)}"
    )


if __name__ == "__main__":
    main()
