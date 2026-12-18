import _opcode
import opcode

# Direct _opcode constants and metadata queries
print("enable_spec:", _opcode.ENABLE_SPECIALIZATION)
print("spec_stats:", _opcode.get_specialization_stats())
print("nb_ops:", len(_opcode.get_nb_ops()), _opcode.get_nb_ops()[0], _opcode.get_nb_ops()[-1])
print("intr1:", len(_opcode.get_intrinsic1_descs()), _opcode.get_intrinsic1_descs()[:3])
print("intr2:", len(_opcode.get_intrinsic2_descs()), _opcode.get_intrinsic2_descs()[:3])
print("special:", _opcode.get_special_method_names())

# Exhaustive predicate counts over 0..255
print("counts:",
      sum(1 for i in range(256) if _opcode.is_valid(i)),
      sum(1 for i in range(256) if _opcode.has_arg(i)),
      sum(1 for i in range(256) if _opcode.has_const(i)),
      sum(1 for i in range(256) if _opcode.has_name(i)),
      sum(1 for i in range(256) if _opcode.has_jump(i)),
      sum(1 for i in range(256) if _opcode.has_free(i)),
      sum(1 for i in range(256) if _opcode.has_local(i)),
      sum(1 for i in range(256) if _opcode.has_exc(i)))

# Out-of-range checks
print("oob:", _opcode.is_valid(-1), _opcode.is_valid(256), _opcode.has_arg(999))

# stack_effect checks (no-arg, fixed-arg, oparg-dependent, jump kwarg, errors)
print("se_nop:", opcode.stack_effect(opcode.opmap["NOP"]))
print("se_const:", opcode.stack_effect(opcode.opmap["LOAD_CONST"], 0))
print("se_bin:", opcode.stack_effect(opcode.opmap["BINARY_OP"], 0))
print("se_call:", [opcode.stack_effect(opcode.opmap["CALL"], a) for a in (0, 1, 3)])
print("se_list:", [opcode.stack_effect(opcode.opmap["BUILD_LIST"], a) for a in (0, 2, 5)])
print("se_map:", [opcode.stack_effect(opcode.opmap["BUILD_MAP"], a) for a in (0, 1, 3)])
print("se_unpack:", opcode.stack_effect(opcode.opmap["UNPACK_SEQUENCE"], 4), opcode.stack_effect(opcode.opmap["UNPACK_EX"], 0x0203))
print("se_attr:", [opcode.stack_effect(opcode.opmap["LOAD_ATTR"], a) for a in (0, 1, 2, 3)])
print("se_glob:", [opcode.stack_effect(opcode.opmap["LOAD_GLOBAL"], a) for a in (0, 1)])
print("se_jump:", opcode.stack_effect(opcode.opmap["POP_JUMP_IF_FALSE"], 10, jump=True),
      opcode.stack_effect(opcode.opmap["POP_JUMP_IF_FALSE"], 10, jump=False))

try:
    opcode.stack_effect(999)
except ValueError as e:
    print("se_err:", str(e))

# Unmodified CPython Lib/opcode.py checks
print("opcode_lists:", len(opcode.hasarg), len(opcode.hasconst), len(opcode.hasname),
      len(opcode.hasjump), len(opcode.hasfree), len(opcode.haslocal), len(opcode.hasexc))
print("opname_check:", opcode.opname[opcode.opmap["LOAD_CONST"]], opcode.opname[opcode.opmap["RETURN_VALUE"]])
print("cmp_op:", opcode.cmp_op)
print("ext_arg:", opcode.EXTENDED_ARG, opcode.HAVE_ARGUMENT)
print("cache_entries:", opcode._inline_cache_entries["LOAD_GLOBAL"], opcode._inline_cache_entries["CALL"])
