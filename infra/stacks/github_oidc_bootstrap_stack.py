from aws_cdk import (
    Stack,
    CfnOutput,
    aws_iam as iam,
)
from constructs import Construct


class GithubOidcBootstrapStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, config: dict, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        account_id = config["account"]
        github_owner = config["github"]["owner"]
        github_repo = config["github"]["repo"]

        # provider = iam.OpenIdConnectProvider(
        #     self,
        #     "GitHubOidcProvider",
        #     url="https://token.actions.githubusercontent.com",
        #     client_ids=["sts.amazonaws.com"],
        # )
        provider = iam.OpenIdConnectProvider.from_open_id_connect_provider_arn(
            self,
            "GitHubOidcProvider",
            f"arn:aws:iam::{config['account']}:oidc-provider/token.actions.githubusercontent.com"
        )

        dev_role = iam.Role(
            self,
            "GitHubActionsDevRole",
            role_name="github-actions-dev-role",
            assumed_by=iam.WebIdentityPrincipal(
                provider.open_id_connect_provider_arn,
                conditions={
                    "StringEquals": {
                        "token.actions.githubusercontent.com:aud": "sts.amazonaws.com"
                    },
                    "StringLike": {
                        "token.actions.githubusercontent.com:sub": f"repo:{github_owner}/{github_repo}:ref:refs/heads/dev"
                    },
                },
            ),
            description="GitHub Actions role for dev deployments",
        )

        prod_role = iam.Role(
            self,
            "GitHubActionsProdRole",
            role_name="github-actions-prod-role",
            assumed_by=iam.WebIdentityPrincipal(
                provider.open_id_connect_provider_arn,
                conditions={
                    "StringEquals": {
                        "token.actions.githubusercontent.com:aud": "sts.amazonaws.com"
                    },
                    "StringLike": {
                        "token.actions.githubusercontent.com:sub": f"repo:{github_owner}/{github_repo}:ref:refs/heads/main"
                    },
                },
            ),
            description="GitHub Actions role for prod deployments",
        )

        # برای شروع ساده. بعداً محدودترش کن.
        admin_policy = iam.ManagedPolicy.from_aws_managed_policy_name("AdministratorAccess")
        dev_role.add_managed_policy(admin_policy)
        prod_role.add_managed_policy(admin_policy)

        CfnOutput(self, "GitHubOidcProviderArn", value=provider.open_id_connect_provider_arn)
        CfnOutput(self, "GitHubActionsDevRoleArn", value=dev_role.role_arn)
        CfnOutput(self, "GitHubActionsProdRoleArn", value=prod_role.role_arn)