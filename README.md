# DBP AWS Infra with CDK Python

## Environments
- dev
- prod

## Stacks
- FrontendStack: S3 + CloudFront
- ApiStack: Lambda + API Gateway

## Local setup

```bash
cd infra
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
npm install -g aws-cdk
cdk synth -c env=dev
cdk deploy --all -c env=dev