#!/usr/bin/env python3
import json
import os

import aws_cdk as cdk

from stacks.frontend_stack import FrontendStack
from stacks.api_stack import ApiStack
# from stacks.github_oidc_bootstrap_stack import GithubOidcBootstrapStack
from stacks.cicd_stack import CicdStack


def load_config(env_name: str) -> dict:
    config_path = os.path.join(os.path.dirname(__file__), "config", f"{env_name}.json")
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


app = cdk.App()

deploy_env = app.node.try_get_context("env") or os.getenv("DEPLOY_ENV", "dev")
config = load_config(deploy_env)

project_name = config["project_name"]
environment = config["environment"]

aws_env = cdk.Environment(
    account=config["account"],
    region=config["region"],
)

frontend_stack = FrontendStack(
    app,
    f"{project_name}-{environment}-frontend",
    config=config,
    env=aws_env,
)

api_stack = ApiStack(
    app,
    f"{project_name}-{environment}-api",
    config=config,
    env=aws_env,
)

api_stack.add_dependency(frontend_stack)


# github_bootstrap_stack = GithubOidcBootstrapStack(
#     app,
#     f"{project_name}-github-oidc-bootstrap",
#     config=config,
#     env=aws_env,
# )


cicd_stack = CicdStack(
    app,
    f"{project_name}-{environment}-cicd",
    config=config,
    env=aws_env,
)


cdk.Tags.of(app).add("Project", project_name)
cdk.Tags.of(app).add("Environment", environment)

app.synth()