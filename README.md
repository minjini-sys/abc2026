# AI Quant Maker

> **"Quant investing through conversation"** — an inclusive AI service that helps beginners turn investment ideas into testable quantitative hypotheses and understand backtest results in plain language.

AI Quant Maker was developed for the **2026 ABC Camp Hackathon — Inclusive AI Challenge**. The project lowers the technical barrier to quantitative investing by guiding users through a conversational interview, translating their answers into structured factor strategies, backtesting those strategies, and explaining both potential returns and risks.

## Key Features

1. **Conversational hypothesis generation**
   - Guides users through a short interview
   - Generates multiple investment hypotheses
   - Converts each hypothesis into validated factor conditions

2. **Quantitative backtesting**
   - Tests factor strategies with historical market and financial data
   - Calculates metrics such as annualized return, maximum drawdown, and Sharpe ratio
   - Visualizes portfolio performance and factor composition

3. **Beginner-friendly explanations**
   - Explains results with accessible language and analogies
   - Presents counterarguments and failure scenarios
   - Focuses on education and simulated investing rather than real-money trading

## Architecture

The application consists of a Next.js web frontend, a FastAPI backend, a quantitative backtesting engine, and LLM-based hypothesis and explanation modules.

The AWS infrastructure is defined as code with Terraform and includes:

- A multi-AZ VPC with public and private subnets
- Amazon ECS on AWS Fargate for the web and API containers
- Amazon ECR for container images
- An Application Load Balancer for traffic routing
- Amazon RDS for PostgreSQL
- Amazon EFS for persistent application data
- AWS Secrets Manager for API credentials
- Amazon Route 53 and AWS Certificate Manager for DNS and HTTPS
- AWS CodeBuild for the container build pipeline
- Security groups and IAM roles for access control

## Deployment

The infrastructure was provisioned with `terraform apply`, the application was deployed to AWS, and an end-to-end demonstration was completed. During deployment, the team validated container routing, networking, database connectivity, persistent storage, secret injection, and service integration.

Because several resources—including NAT Gateway, ALB, Fargate, RDS, and EFS—incur ongoing charges, deployed resources may be stopped or destroyed after demonstrations to control costs.

## Repository Structure

```text
abc2026/
├── web/       # Next.js frontend
├── api/       # FastAPI backend
├── app/       # Quant and AI application modules
├── infra/     # Terraform and AWS deployment configuration
└── PLAN.md    # Original project plan
```

For detailed infrastructure instructions, see [infra/README.md](infra/README.md).

## Technology Stack

- **Frontend:** Next.js
- **Backend:** FastAPI, Python
- **Infrastructure:** AWS, Terraform, Docker
- **Cloud services:** ECS Fargate, ECR, ALB, RDS, EFS, Secrets Manager, Route 53, ACM, CodeBuild
- **Data and AI:** Financial market data, quantitative factor models, LLM APIs

## Disclaimer

This project is intended for education and simulated strategy research. It does not execute real trades or provide personalized financial advice.
