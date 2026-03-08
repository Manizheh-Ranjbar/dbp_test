from aws_cdk import (
    Stack,
    Duration,
    CfnOutput,
)
from constructs import Construct

from aws_cdk import aws_lambda as _lambda
from aws_cdk import aws_apigateway as apigw


class ApiStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, config: dict, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        project_name = config["project_name"]
        environment = config["environment"]
        api_cfg = config["api"]

        hello_fn = _lambda.Function(
            self,
            "HelloFunction",
            function_name=f"{project_name}-{environment}-hello",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="app.handler",
            code=_lambda.Code.from_asset("lambda/hello"),
            memory_size=api_cfg.get("lambda_memory_mb", 256),
            timeout=Duration.seconds(api_cfg.get("lambda_timeout_seconds", 15)),
            environment={
                "APP_ENV": environment,
                "PROJECT_NAME": project_name,
            },
        )

        api = apigw.RestApi(
            self,
            "RestApi",
            rest_api_name=f"{project_name}-{environment}-api",
            deploy_options=apigw.StageOptions(
                stage_name=environment,
            ),
            default_cors_preflight_options=apigw.CorsOptions(
                allow_origins=apigw.Cors.ALL_ORIGINS,
                allow_methods=apigw.Cors.ALL_METHODS,
                allow_headers=["Content-Type", "Authorization"],
            ),
        )

        hello_resource = api.root.add_resource("hello")
        hello_resource.add_method("GET", apigw.LambdaIntegration(hello_fn))

        CfnOutput(
            self,
            "ApiUrl",
            value=api.url,
        )