/* canopy runtime: modular ISO C11 dynamic evaluator for eval(), exec(), and compile().
 * Standalone 39th translation unit: pulled into the linked binary ONLY when a program
 * has a reachable reference to builtin eval, exec, or compile (or builtins module). */
#include "rt_internal.h"
#include "rt_core_eval.inc"
