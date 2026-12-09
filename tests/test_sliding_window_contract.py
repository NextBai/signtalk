"""AST contract tests for the sliding-window inference configuration.

`sliding_window_inference.py` imports TensorFlow, Keras, MediaPipe and OpenAI at
module scope, so importing it in CI would require the full inference stack.
These tests read the module's AST instead and pin the constants that the app,
training scripts and documentation rely on.
"""
from __future__ import annotations

import ast
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "sliding_window_inference.py"


def _module() -> ast.Module:
    return ast.parse(MODULE.read_text(encoding="utf-8"), filename=str(MODULE))


def _class(name: str) -> ast.ClassDef:
    for node in _module().body:
        if isinstance(node, ast.ClassDef) and node.name == name:
            return node
    raise AssertionError(f"class {name} not found in {MODULE.name}")


def _class_assignments(name: str) -> dict[str, object]:
    values: dict[str, object] = {}
    for node in _class(name).body:
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            if isinstance(target, ast.Name):
                try:
                    values[target.id] = ast.literal_eval(node.value)
                except ValueError:
                    continue
    return values


def test_sliding_window_constants_are_pinned() -> None:
    values = _class_assignments("SlidingWindowInference")
    assert values["WINDOW_SIZE"] == 80
    assert values["TARGET_FPS"] == 30
    assert values["TARGET_WIDTH"] == 224
    assert values["TARGET_HEIGHT"] == 224


def test_init_default_stride_is_60() -> None:
    init = next(
        node
        for node in _class("SlidingWindowInference").body
        if isinstance(node, ast.FunctionDef) and node.name == "__init__"
    )
    args = init.args.args
    defaults = init.args.defaults
    default_by_name = {
        arg.arg: default
        for arg, default in zip(args[-len(defaults) :], defaults, strict=True)
    }
    assert ast.literal_eval(default_by_name["stride"]) == 60


def test_expected_classes_and_entrypoint_exist() -> None:
    tree = _module()
    class_names = {node.name for node in tree.body if isinstance(node, ast.ClassDef)}
    assert {"FocalLoss", "MixupAccuracy", "MixupTop3Accuracy", "SlidingWindowInference"} <= class_names
    assert any(
        isinstance(node, ast.FunctionDef) and node.name == "main" for node in tree.body
    )
