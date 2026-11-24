# Compiler Design Guide: DSL-Driven Character Motion Controller

## 1. Project Overview (For Next Month)
- **Title:** Domain-Specific Language (DSL) & Compiler for 3D Scene Motion Control
- **Subject:** Compiler Design (CD)
- **Concept:** Reuse the 3D town and character assets developed for the FCG project. Instead of pre-baked keyframe animations, the character's actions will be directed by a custom script written in a custom DSL (e.g., `SwordigoLang`), compiled into an intermediate representation (IR), and executed inside Blender.

---

## 2. Compiler Pipeline & Phases

```
Source Code (.swrd) 
   │
   ▼ [Phase 1: Lexical Analysis (Lexer)]
Token Stream (KEYWORD, IDENTIFIER, NUMBER, OPERATOR)
   │
   ▼ [Phase 2: Syntax Analysis (Parser)]
Abstract Syntax Tree (AST) (Grammar / CFG verification)
   │
   ▼ [Phase 3: Semantic Analysis]
Type/Bounds Checking (e.g., speed > 0, valid directions, boundary limits)
   │
   ▼ [Phase 4: Intermediate Code Generation (IR / Bytecode)]
Opcode Sequence: [OP_MOVE 5, OP_TURN 90, OP_WAIT 2, OP_HIDE]
   │
   ▼ [Phase 5: Target Code Generation / Interpreter]
Blender Python Motion Driver (bpy keyframes / transforms execution)
```

---

## 3. Sample Custom DSL Specification (`SwordigoLang`)
```text
// Example Script: escape_town.swrd
START_SCENE

SPEED = 3.5

WHILE NOT AT_GATE:
    MOVE FORWARD 4
    IF GUARD_FACING_ME:
        HIDE BEHIND "Barrel_01"
        WAIT 3
    ELSE:
        MOVE FORWARD 6
        ROTATE -45

ESCAPE
END_SCENE
```

---

## 4. Key Compiler Design Deliverables
1. **Formal Grammar (EBNF / Context-Free Grammar):** Definition of commands, loops, and conditions.
2. **Lexer & Parser:** Handcrafted (Python recursive descent) or generator-based (PLY, ANTLR, or Lex/Yacc).
3. **Symbol Table & Error Handling:** Detailed syntax/semantic error reporting (e.g., invalid command on line $N$).
4. **Execution Engine:** Python bridge feeding commands directly into the Blender scene created in the FCG phase.

---

<!--
FCG INTEGRATION HOOKS:
- The target output maps 1:1 to Blender object transforms:
    OP_MOVE distance   --> bpy.ops.transform.translate or keyframe insert
    OP_ROTATE angle    --> object.rotation_euler.z += radians(angle)
    OP_HIDE            --> scale/crouch interpolation behind target obstacle
-->
