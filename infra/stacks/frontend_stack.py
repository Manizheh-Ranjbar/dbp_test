from aws_cdk import (
    Stack,
    RemovalPolicy,
    CfnOutput,
    Duration,
)
from constructs import Construct

from aws_cdk import aws_s3 as s3
from aws_cdk import aws_cloudfront as cloudfront
from aws_cdk import aws_cloudfront_origins as origins
from aws_cdk import aws_s3_deployment as s3deploy


class FrontendStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, config: dict, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        project_name = config["project_name"]
        environment = config["environment"]
        frontend_cfg = config["frontend"]

        removal_policy = (
            RemovalPolicy.DESTROY
            if frontend_cfg.get("bucket_removal_policy_destroy", False)
            else RemovalPolicy.RETAIN
        )

        auto_delete_objects = frontend_cfg.get("bucket_removal_policy_destroy", False)

        self.site_bucket = s3.Bucket(
            self,
            "FrontendBucket",
            bucket_name=f"{project_name}-{environment}-frontend-site".lower(),
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            encryption=s3.BucketEncryption.S3_MANAGED,
            versioned=True,
            removal_policy=removal_policy,
            auto_delete_objects=auto_delete_objects,
        )

        self.distribution = cloudfront.Distribution(
            self,
            "FrontendDistribution",
            default_behavior=cloudfront.BehaviorOptions(
                origin=origins.S3BucketOrigin.with_origin_access_control(self.site_bucket),
                viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
                cache_policy=cloudfront.CachePolicy.CACHING_OPTIMIZED,
            ),
            default_root_object="index.html",
            comment=f"{project_name}-{environment}-frontend",
            enable_logging=True,
        )

        s3deploy.BucketDeployment(
            self,
            "DeployFrontendPlaceholder",
            destination_bucket=self.site_bucket,
            sources=[s3deploy.Source.asset("../frontend/build")],
            distribution=self.distribution,
            distribution_paths=["/*"],
        )

        CfnOutput(
            self,
            "FrontendBucketName",
            value=self.site_bucket.bucket_name,
        )

        CfnOutput(
            self,
            "CloudFrontUrl",
            value=f"https://{self.distribution.distribution_domain_name}",
        )