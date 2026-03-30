import ast
import sys
import json
import os

class MojoTranspilerAnalyzer(ast.NodeVisitor):
    def __init__(self, source_code):
        self.source_code = source_code
        self.heavy_nodes = []
        self.variable_types = {}

    def visit_For(self, node):
        # Identify nested loops or loops with heavy computations
        loop_complexity = 0
        for child in ast.walk(node):
            if isinstance(child, (ast.For, ast.While)):
                loop_complexity += 1
            if isinstance(child, (ast.BinOp, ast.AugAssign)):
                loop_complexity += 0.5
            # Identify matrix/tensor operations
            if isinstance(child, ast.Call):
                if isinstance(child.func, ast.Attribute) and child.func.attr in ['matmul', 'dot', 'matmul_']:
                    loop_complexity += 2.0
                elif isinstance(child.func, ast.Name) and child.func.id in ['matmul', 'dot']:
                    loop_complexity += 2.0

        self.heavy_nodes.append({
            "type": "Loop",
            "lineno": node.lineno,
            "complexity": loop_complexity,
            "snippet": self._get_snippet(node)
        })
        self.generic_visit(node)

    def visit_Assign(self, node):
        for target in node.targets:
            if isinstance(target, ast.Name):
                # Simple heuristic for type flagging
                type_hint = "unknown"
                if isinstance(node.value, ast.Constant):
                    type_hint = type(node.value.value).__name__
                elif isinstance(node.value, ast.Call):
                    if isinstance(node.value.func, ast.Name) and node.value.func.id == "int":
                        type_hint = "int"

                self.variable_types[target.id] = type_hint
        self.generic_visit(node)

    def _get_snippet(self, node):
        lines = self.source_code.splitlines()
        return lines[node.lineno-1].strip()

    def report(self):
        return {
            "heavy_computational_nodes": self.heavy_nodes,
            "variable_type_map": self.variable_types
        }

    def generate_llm_prompt(self, heavy_node):
        snippet = heavy_node['snippet']
        prompt = f"""
Identify the high-performance equivalent of this Python block in Mojo.
Focus on: SIMD Vectorization, memory ownership (borrowed/inout), and parallel execution.
Provide the most 'Hardware-Optimized' version.

Python Block:
{snippet}
"""
        return prompt

def analyze_file(filepath):
    with open(filepath, "r") as f:
        code = f.read()

    tree = ast.parse(code)
    analyzer = MojoTranspilerAnalyzer(code)
    analyzer.visit(tree)

    report = analyzer.report()

    # Identify bridge mappings
    with open("amo_dictionary.json", "r") as f:
        dictionary = json.load(f)

    findings = {
        "analysis": report,
        "suggested_mappings": []
    }

    for node in tree.body:
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                for entry in dictionary:
                    if entry['python_lib'] == node.module and entry['python_method'] == alias.name:
                        findings['suggested_mappings'].append(entry)

    print(json.dumps(findings, indent=2))

    if report["heavy_computational_nodes"]:
        print("\n--- LLM Refactoring Prompt for Heaviest Node ---")
        print(analyzer.generate_llm_prompt(report["heavy_computational_nodes"][0]))

if __name__ == "__main__":
    if len(sys.argv) > 1:
        analyze_file(sys.argv[1])
    else:
        print("Usage: python3 amo_ast_analyzer.py <file.py>")
