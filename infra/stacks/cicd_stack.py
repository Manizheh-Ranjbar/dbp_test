from aws_cdk import (
    Stack,
    aws_s3 as s3,
    aws_iam as iam,
    aws_codebuild as codebuild,
    aws_codepipeline as codepipeline,
    aws_codepipeline_actions as cpactions,
)
from constructs import Construct


class CicdStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, config: dict, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        project_name = config["project_name"]
        environment = config["environment"]
        github_cfg = config["github"]

        artifact_bucket = s3.Bucket(
            self,
            "ArtifactsBucket",
            versioned=True,
        )

        pipeline = codepipeline.Pipeline(
            self,
            "Pipeline",
            pipeline_name=f"{project_name}-{environment}-pipeline",
            artifact_bucket=artifact_bucket,
        )

        source_output = codepipeline.Artifact("SourceOutput")

        source_action = cpactions.CodeStarConnectionsSourceAction(
            action_name="GitHubSource",
            owner=github_cfg["owner"],
            repo=github_cfg["repo"],
            branch=github_cfg["branch"],
            connection_arn=github_cfg["connection_arn"],
            output=source_output,
        )

        build_project = codebuild.PipelineProject(
            self,
            "DeployProject",
            project_name=f"{project_name}-{environment}-deploy",
            environment=codebuild.BuildEnvironment(
                build_image=codebuild.LinuxBuildImage.STANDARD_7_0,
            ),
            build_spec=codebuild.BuildSpec.from_source_filename(
                f"infra/buildspec/deploy-{environment}.yml"
            ),
        )

        build_project.add_to_role_policy(
            iam.PolicyStatement(
                actions=["cloudformation:*", "s3:*", "lambda:*", "apigateway:*", "iam:*", "cloudfront:*", "dynamodb:*", "states:*", "logs:*", "ssm:*", "cognito-idp:*"],
                resources=["*"],
            )
        )

        build_action = cpactions.CodeBuildAction(
            action_name="Deploy",
            project=build_project,
            input=source_output,
        )

        pipeline.add_stage(
            stage_name="Source",
            actions=[source_action],
        )

        pipeline.add_stage(
            stage_name="Deploy",
            actions=[build_action],
        )