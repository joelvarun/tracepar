"""Example agent traces for demonstration and testing.

Each function returns a dict that can be passed to Trace.from_dict().
Traces represent realistic LLM agent workflows with a mix of
dependent and independent steps.
"""


def web_research_trace() -> dict:
    """Web research agent: search multiple topics, fetch, summarize, synthesize."""
    return {
        "name": "Web Research Agent",
        "steps": [
            {
                "id": "parse_query",
                "action": "parse_query",
                "inputs": {"raw_query": "Compare transformer architectures for edge deployment"},
                "outputs": {"topics": ["transformer pruning", "mobile transformers", "quantized attention"]},
                "duration_ms": 150,
            },
            {
                "id": "search_1",
                "action": "web_search",
                "inputs": {"query": "$parse_query.outputs.topics[0]"},
                "outputs": {"results": ["paper1", "paper2", "paper3"]},
                "duration_ms": 1200,
            },
            {
                "id": "search_2",
                "action": "web_search",
                "inputs": {"query": "$parse_query.outputs.topics[1]"},
                "outputs": {"results": ["paper4", "paper5"]},
                "duration_ms": 980,
            },
            {
                "id": "search_3",
                "action": "web_search",
                "inputs": {"query": "$parse_query.outputs.topics[2]"},
                "outputs": {"results": ["paper6", "paper7", "paper8"]},
                "duration_ms": 1100,
            },
            {
                "id": "fetch_1",
                "action": "fetch_pages",
                "inputs": {"urls": "$search_1.outputs.results"},
                "outputs": {"content": "...full text..."},
                "duration_ms": 2200,
            },
            {
                "id": "fetch_2",
                "action": "fetch_pages",
                "inputs": {"urls": "$search_2.outputs.results"},
                "outputs": {"content": "...full text..."},
                "duration_ms": 1800,
            },
            {
                "id": "fetch_3",
                "action": "fetch_pages",
                "inputs": {"urls": "$search_3.outputs.results"},
                "outputs": {"content": "...full text..."},
                "duration_ms": 2000,
            },
            {
                "id": "summarize_1",
                "action": "llm_summarize",
                "inputs": {"text": "$fetch_1.outputs.content"},
                "outputs": {"summary": "Transformer pruning reduces..."},
                "duration_ms": 3500,
            },
            {
                "id": "summarize_2",
                "action": "llm_summarize",
                "inputs": {"text": "$fetch_2.outputs.content"},
                "outputs": {"summary": "Mobile transformers achieve..."},
                "duration_ms": 3200,
            },
            {
                "id": "summarize_3",
                "action": "llm_summarize",
                "inputs": {"text": "$fetch_3.outputs.content"},
                "outputs": {"summary": "Quantized attention enables..."},
                "duration_ms": 3400,
            },
            {
                "id": "synthesize",
                "action": "llm_synthesize",
                "inputs": {
                    "summaries": [
                        "$summarize_1.outputs.summary",
                        "$summarize_2.outputs.summary",
                        "$summarize_3.outputs.summary",
                    ]
                },
                "outputs": {"report": "Comprehensive comparison..."},
                "duration_ms": 4500,
            },
            {
                "id": "format",
                "action": "format_output",
                "inputs": {"report": "$synthesize.outputs.report"},
                "outputs": {"formatted": "# Edge Transformer Comparison\n..."},
                "duration_ms": 200,
            },
        ],
    }


def data_pipeline_trace() -> dict:
    """Data pipeline agent: fetch from multiple sources, clean, merge, analyze."""
    return {
        "name": "Data Pipeline Agent",
        "steps": [
            {
                "id": "plan",
                "action": "plan_pipeline",
                "inputs": {"task": "quarterly revenue analysis"},
                "outputs": {"sources": ["sales_db", "crm_api", "finance_sheet"]},
                "duration_ms": 800,
            },
            {
                "id": "fetch_sales",
                "action": "query_database",
                "inputs": {"source": "$plan.outputs.sources[0]", "query": "SELECT * FROM sales WHERE quarter=Q1"},
                "outputs": {"rows": 14520, "data": "..."},
                "duration_ms": 1500,
            },
            {
                "id": "fetch_crm",
                "action": "api_call",
                "inputs": {"source": "$plan.outputs.sources[1]", "endpoint": "/contacts/export"},
                "outputs": {"rows": 8300, "data": "..."},
                "duration_ms": 2200,
            },
            {
                "id": "fetch_finance",
                "action": "read_spreadsheet",
                "inputs": {"source": "$plan.outputs.sources[2]", "sheet": "Q1_2026"},
                "outputs": {"rows": 340, "data": "..."},
                "duration_ms": 1800,
            },
            {
                "id": "clean_sales",
                "action": "clean_data",
                "inputs": {"data": "$fetch_sales.outputs.data", "rules": "dedupe,normalize_dates"},
                "outputs": {"clean_rows": 13890},
                "duration_ms": 600,
            },
            {
                "id": "clean_crm",
                "action": "clean_data",
                "inputs": {"data": "$fetch_crm.outputs.data", "rules": "dedupe,normalize_names"},
                "outputs": {"clean_rows": 7650},
                "duration_ms": 750,
            },
            {
                "id": "clean_finance",
                "action": "clean_data",
                "inputs": {"data": "$fetch_finance.outputs.data", "rules": "validate_amounts"},
                "outputs": {"clean_rows": 338},
                "duration_ms": 500,
            },
            {
                "id": "merge",
                "action": "merge_datasets",
                "inputs": {
                    "datasets": [
                        "$clean_sales.outputs.clean_rows",
                        "$clean_crm.outputs.clean_rows",
                        "$clean_finance.outputs.clean_rows",
                    ]
                },
                "outputs": {"merged_rows": 21878},
                "duration_ms": 400,
            },
            {
                "id": "analyze",
                "action": "llm_analyze",
                "inputs": {"data": "$merge.outputs.merged_rows"},
                "outputs": {"insights": ["Revenue up 12%", "Churn down 3%"]},
                "duration_ms": 5000,
            },
            {
                "id": "visualize",
                "action": "generate_charts",
                "inputs": {"data": "$merge.outputs.merged_rows", "insights": "$analyze.outputs.insights"},
                "outputs": {"charts": ["revenue.png", "churn.png"]},
                "duration_ms": 1200,
            },
            {
                "id": "report",
                "action": "llm_write_report",
                "inputs": {"insights": "$analyze.outputs.insights", "charts": "$visualize.outputs.charts"},
                "outputs": {"report_path": "Q1_report.pdf"},
                "duration_ms": 4000,
            },
        ],
    }


def code_review_trace() -> dict:
    """Code review agent: parse diff, run parallel checks, aggregate, post review."""
    return {
        "name": "Code Review Agent",
        "steps": [
            {
                "id": "fetch_diff",
                "action": "git_diff",
                "inputs": {"pr": 142, "repo": "acme/backend"},
                "outputs": {"diff": "...", "files": ["api.py", "models.py", "tests.py"]},
                "duration_ms": 300,
            },
            {
                "id": "parse_ast",
                "action": "parse_code",
                "inputs": {"diff": "$fetch_diff.outputs.diff"},
                "outputs": {"ast_changes": {"added": 47, "removed": 12, "modified": 23}},
                "duration_ms": 450,
            },
            {
                "id": "check_style",
                "action": "lint_check",
                "inputs": {"files": "$fetch_diff.outputs.files"},
                "outputs": {"issues": 3},
                "duration_ms": 800,
            },
            {
                "id": "check_types",
                "action": "type_check",
                "inputs": {"files": "$fetch_diff.outputs.files"},
                "outputs": {"errors": 0},
                "duration_ms": 1200,
            },
            {
                "id": "check_security",
                "action": "security_scan",
                "inputs": {"diff": "$fetch_diff.outputs.diff"},
                "outputs": {"vulnerabilities": 1},
                "duration_ms": 1500,
            },
            {
                "id": "check_perf",
                "action": "perf_analysis",
                "inputs": {"ast": "$parse_ast.outputs.ast_changes"},
                "outputs": {"perf_issues": 2},
                "duration_ms": 2000,
            },
            {
                "id": "check_tests",
                "action": "test_coverage",
                "inputs": {"files": "$fetch_diff.outputs.files"},
                "outputs": {"coverage": 0.85},
                "duration_ms": 3000,
            },
            {
                "id": "llm_review",
                "action": "llm_deep_review",
                "inputs": {"diff": "$fetch_diff.outputs.diff", "ast": "$parse_ast.outputs.ast_changes"},
                "outputs": {"comments": 5},
                "duration_ms": 5000,
            },
            {
                "id": "aggregate",
                "action": "aggregate_findings",
                "inputs": {
                    "style": "$check_style.outputs.issues",
                    "types": "$check_types.outputs.errors",
                    "security": "$check_security.outputs.vulnerabilities",
                    "perf": "$check_perf.outputs.perf_issues",
                    "tests": "$check_tests.outputs.coverage",
                    "review": "$llm_review.outputs.comments",
                },
                "outputs": {"total_findings": 11},
                "duration_ms": 300,
            },
            {
                "id": "prioritize",
                "action": "llm_prioritize",
                "inputs": {"findings": "$aggregate.outputs.total_findings"},
                "outputs": {"prioritized": "..."},
                "duration_ms": 2000,
            },
            {
                "id": "post_review",
                "action": "post_github_review",
                "inputs": {"review": "$prioritize.outputs.prioritized", "pr": 142},
                "outputs": {"posted": True},
                "duration_ms": 500,
            },
        ],
    }


def ml_experiment_trace() -> dict:
    """ML experiment agent: load data, preprocess, train multiple configs in parallel, select best."""
    return {
        "name": "ML Experiment Agent",
        "steps": [
            {
                "id": "load_data",
                "action": "load_dataset",
                "inputs": {"name": "classification_benchmark_v3"},
                "outputs": {"train_size": 50000, "test_size": 10000},
                "duration_ms": 2000,
            },
            {
                "id": "preprocess",
                "action": "preprocess",
                "inputs": {"data": "$load_data.outputs.train_size"},
                "outputs": {"processed": True},
                "duration_ms": 1500,
            },
            {
                "id": "split_val",
                "action": "create_validation_split",
                "inputs": {"data": "$preprocess.outputs.processed"},
                "outputs": {"train_split": 40000, "val_split": 10000},
                "duration_ms": 300,
            },
            {
                "id": "train_cfg1",
                "action": "train_model",
                "inputs": {"data": "$split_val.outputs.train_split", "lr": 0.001, "layers": 3},
                "outputs": {"val_acc": 0.87},
                "duration_ms": 8000,
            },
            {
                "id": "train_cfg2",
                "action": "train_model",
                "inputs": {"data": "$split_val.outputs.train_split", "lr": 0.01, "layers": 2},
                "outputs": {"val_acc": 0.84},
                "duration_ms": 6000,
            },
            {
                "id": "train_cfg3",
                "action": "train_model",
                "inputs": {"data": "$split_val.outputs.train_split", "lr": 0.0005, "layers": 4},
                "outputs": {"val_acc": 0.89},
                "duration_ms": 12000,
            },
            {
                "id": "train_cfg4",
                "action": "train_model",
                "inputs": {"data": "$split_val.outputs.train_split", "lr": 0.005, "layers": 3},
                "outputs": {"val_acc": 0.86},
                "duration_ms": 7500,
            },
            {
                "id": "select_best",
                "action": "compare_models",
                "inputs": {
                    "results": [
                        "$train_cfg1.outputs.val_acc",
                        "$train_cfg2.outputs.val_acc",
                        "$train_cfg3.outputs.val_acc",
                        "$train_cfg4.outputs.val_acc",
                    ]
                },
                "outputs": {"best_config": "cfg3", "best_acc": 0.89},
                "duration_ms": 200,
            },
            {
                "id": "evaluate",
                "action": "evaluate_on_test",
                "inputs": {"model": "$train_cfg3.outputs.val_acc", "test": "$load_data.outputs.test_size"},
                "outputs": {"test_acc": 0.88},
                "duration_ms": 3000,
            },
            {
                "id": "log_results",
                "action": "log_experiment",
                "inputs": {"results": "$evaluate.outputs.test_acc", "config": "$select_best.outputs.best_config"},
                "outputs": {"logged": True},
                "duration_ms": 500,
            },
        ],
    }


def deployment_trace() -> dict:
    """Deployment agent: checkout, build, test, deploy staging, smoke test, deploy prod."""
    return {
        "name": "Deployment Agent",
        "steps": [
            {
                "id": "checkout",
                "action": "git_checkout",
                "inputs": {"branch": "release/v2.3"},
                "outputs": {"sha": "a1b2c3d"},
                "duration_ms": 500,
            },
            {
                "id": "install_deps",
                "action": "install_dependencies",
                "inputs": {"sha": "$checkout.outputs.sha"},
                "outputs": {"installed": True},
                "duration_ms": 8000,
            },
            {
                "id": "lint",
                "action": "run_linter",
                "inputs": {"sha": "$checkout.outputs.sha"},
                "outputs": {"passed": True},
                "duration_ms": 3000,
            },
            {
                "id": "unit_test",
                "action": "run_unit_tests",
                "inputs": {"sha": "$checkout.outputs.sha"},
                "outputs": {"passed": True, "coverage": 0.92},
                "duration_ms": 12000,
            },
            {
                "id": "build",
                "action": "build_artifact",
                "inputs": {"sha": "$checkout.outputs.sha", "deps": "$install_deps.outputs.installed"},
                "outputs": {"artifact": "app-v2.3.tar.gz"},
                "duration_ms": 15000,
            },
            {
                "id": "integration_test",
                "action": "run_integration_tests",
                "inputs": {"artifact": "$build.outputs.artifact"},
                "outputs": {"passed": True},
                "duration_ms": 20000,
            },
            {
                "id": "security_scan",
                "action": "scan_artifact",
                "inputs": {"artifact": "$build.outputs.artifact"},
                "outputs": {"clean": True},
                "duration_ms": 5000,
            },
            {
                "id": "stage_deploy",
                "action": "deploy_staging",
                "inputs": {"artifact": "$build.outputs.artifact"},
                "outputs": {"url": "https://staging.example.com"},
                "duration_ms": 10000,
            },
            {
                "id": "smoke_test",
                "action": "run_smoke_tests",
                "inputs": {"url": "$stage_deploy.outputs.url"},
                "outputs": {"passed": True},
                "duration_ms": 8000,
            },
            {
                "id": "prod_deploy",
                "action": "deploy_production",
                "inputs": {"artifact": "$build.outputs.artifact", "smoke_ok": "$smoke_test.outputs.passed"},
                "outputs": {"url": "https://app.example.com"},
                "duration_ms": 12000,
            },
            {
                "id": "notify",
                "action": "send_notification",
                "inputs": {"url": "$prod_deploy.outputs.url", "sha": "$checkout.outputs.sha"},
                "outputs": {"sent": True},
                "duration_ms": 200,
            },
        ],
    }
