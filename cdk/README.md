# CodebaseGuru: AI-Powered Repository Explorer Agent

> **Observe → Reason → Act**: Intelligent GitHub repository analysis powered by AWS serverless architecture and generative AI.

## 🏆 Hackathon Submission

**Track 2**: Codebase & Repository Explorer Agent  
**Team**: CodebaseGuru  
**Status**: ✅ Fully Functional & Deployed

## 🎯 Overview & Demo

CodebaseGuru is an AI-powered agent that analyzes any public GitHub repository and generates actionable insights following a three-stage workflow:

1. **Observe** – Fetches repository metadata, structure, and recent commits from the GitHub API
2. **Reason** – Uses Amazon Bedrock's Mistral 7B model to analyze code quality, architecture patterns, and potential issues
3. **Act** – Generates a comprehensive health score and stores insights in DynamoDB for historical tracking

**Live API Endpoint**: `https://ph5c7m0o89.execute-api.us-east-1.amazonaws.com/prod/`

### What Makes This Special

This project was built entirely within the constraints of AWS Workshop Studio's restricted environment—no CDK, no CloudShell, no IAM modifications. Every component was deployed manually through the AWS Console, demonstrating practical cloud architecture skills under real-world constraints.

## 🏗️ Architecture

```
┌─────────────────┐
│   User/Client   │
└────────┬────────┘
         │ HTTPS POST
         ▼
┌─────────────────────────┐
│    API Gateway (REST)   │
│  POST / (CORS enabled)  │
└────────┬────────────────┘
         │ Lambda Proxy Integration
         ▼
┌──────────────────────────────────┐
│     AWS Lambda Function          │
│   (OrchestratorLambda)           │
│                                   │
│  1. Parse request                │
│  2. Fetch GitHub data (urllib)   │
│  3. Invoke Bedrock AI            │
│  4. Store results in DynamoDB    │
└─────┬──────────────┬─────────────┘
      │              │
      ▼              ▼
┌──────────────┐  ┌─────────────────┐
│   Amazon     │  │    Amazon       │
│   Bedrock    │  │    DynamoDB     │
│              │  │                 │
│ Mistral 7B   │  │  RepoInsights   │
│  Instruct    │  │  Table          │
└──────────────┘  └─────────────────┘
      │
      │ (Data Source)
      ▼
┌──────────────┐
│  GitHub API  │
│  (Public)    │
└──────────────┘
```

## 🔧 AWS Integration & Score Summary

| AWS Service | Purpose | Integration Details |
|-------------|---------|---------------------|
| **API Gateway** | REST API Front Door | Single `POST /` endpoint triggers analysis workflow |
| **AWS Lambda** | Orchestration & Compute | Python runtime fetches GitHub data and coordinates AI analysis |
| **Amazon Bedrock** | AI Reasoning Core | `mistral.mistral-7b-instruct-v0:2` model generates insights and health scores |
| **Amazon DynamoDB** | Persistence Layer | `RepoInsights` table stores all reports (PK: `repo_name`, SK: `commit_id`) |

### The Complete Loop

```
Request → API Gateway → Lambda → [GitHub API + Bedrock AI] → DynamoDB → Response
```

Each repository analysis:
- Fetches live data from GitHub's public API
- Processes it through Bedrock's generative AI
- Stores timestamped insights in DynamoDB
- Returns actionable recommendations to the user

📁 RepositoryAnalyser Project Structure
RepositoryAnalyser/
├── cdk/                            <-- (Contains old CDK setup files - Kept for documentation)
│   ├── app.py
│   └── cdk/
│       └── cdk_stack.py
|
├── lambda/                         <-- Backend Code Base
│   └── orchestrator/
│       └── lambda_function.py      <-- The final working Python code (Handler: 'handler')
|
├── amplify-upload/                 <-- Source folder for final Frontend zip
│   └── index.html                  <-- Your working, presented frontend
│
├── .gitignore
├── README.md                       <-- Your main documentation file
|
└── RepositoryAnalyser-Frontend.zip <-- FINAL DEPLOYMENT ARTIFACT

## 🚧 Manual Deployment: The Hackathon Story

### The Challenge

This project was built in **AWS Workshop Studio** with significant restrictions:
- ❌ No AWS CDK or CloudFormation
- ❌ No CloudShell access
- ❌ No IAM policy modifications
- ❌ No Lambda Layers (blocked by permissions)
- ✅ Only AWS Console access available

### The Solution: Resourcefulness Under Constraints

#### Critical Decision #1: Leveraging Pre-Existing IAM Role

Instead of creating new IAM roles (impossible), we used the workshop's pre-provisioned role:

**Role Name**: `lambda-iam-role-cfn-ImageEditBackendRole-G68zNHL3jbn3`

**Key Discovery**: This role already contained the exact permissions needed:
- `bedrock:InvokeModel` – For AI analysis
- `dynamodb:PutItem` – For storing results
- `logs:CreateLogGroup/CreateLogStream/PutLogEvents` – For CloudWatch logging

This demonstrated the ability to work with existing infrastructure and validate permissions through testing rather than policy inspection.

#### Critical Decision #2: Using Python's Built-in `urllib` Library

Since Lambda Layers were blocked, external libraries like `requests` couldn't be used. Solution: Use Python's standard library `urllib` to make HTTP calls to the GitHub API.

```python
import urllib.request
import urllib.parse
import json

# Fetch repository data directly
url = f"https://api.github.com/repos/{repo_name}"
with urllib.request.urlopen(url) as response:
    repo_data = json.loads(response.read())
```

**Impact**: This approach required no external dependencies, enabling the Lambda to function with zero setup overhead.

### Step-by-Step Deployment

#### 1. Create DynamoDB Table
```
Console: DynamoDB → Create Table
- Table name: RepoInsights
- Partition key: repo_name (String)
- Sort key: commit_id (String)
- Defaults: On-demand capacity
```

#### 2. Create Lambda Function
```
Console: Lambda → Create Function
- Name: OrchestratorLambda
- Runtime: Python 3.12
- Execution role: Use existing role
  → lambda-iam-role-cfn-ImageEditBackendRole-G68zNHL3jbn3
- Handler: lambda_function.lambda_handler
- Code: [Paste lambda_function.py]
- Deploy
```

#### 3. Create API Gateway
```
Console: API Gateway → Create REST API
- Name: CodebaseGuruAPI
- Endpoint: Regional
- Create POST method:
  - Integration: Lambda Function (OrchestratorLambda)
  - Enable Lambda Proxy Integration
- Enable CORS (Actions → Enable CORS)
- Deploy API:
  - Stage: prod
  - Note Invoke URL
```

#### 4. Test & Validate
```
Use curl, Postman, or PowerShell to send POST requests
- Verify Lambda execution in CloudWatch Logs
- Check DynamoDB for stored items
- Confirm Bedrock invocation in CloudWatch metrics
```

## 💻 Usage

### API Request Format

**Endpoint**: `https://ph5c7m0o89.execute-api.us-east-1.amazonaws.com/prod/`

**Method**: `POST`

**Headers**: `Content-Type: application/json`

**Request Body**:
```json
{
  "repo_name": "torvalds/linux",
  "commit_id": "analysis-001",
  "code_snippet": "Optional: paste specific code for focused analysis"
}
```

### Example: Analyze Linux Kernel

```bash
curl -X POST https://ph5c7m0o89.execute-api.us-east-1.amazonaws.com/prod/ \
  -H "Content-Type: application/json" \
  -d '{
    "repo_name": "torvalds/linux",
    "commit_id": "2024-analysis",
    "code_snippet": ""
  }'
```

### Example: PowerShell

```powershell
Invoke-RestMethod `
  -Uri "https://ph5c7m0o89.execute-api.us-east-1.amazonaws.com/prod/" `
  -Method Post `
  -Body '{"repo_name":"facebook/react","commit_id":"health-check-001"}' `
  -ContentType "application/json"
```

### Response Format

```json
{
  "message": "Analysis complete",
  "repo_name": "torvalds/linux",
  "commit_id": "2024-analysis",
  "analysis": "## Repository Health Score: 92/100\n\n### Strengths:\n- Excellent documentation\n- Active maintenance...\n\n### Recommendations:\n- Consider adding CI/CD workflows\n- Update dependency versions..."
}
```

## 🔍 Viewing Stored Results

1. Navigate to **DynamoDB Console**
2. Select **RepoInsights** table
3. Click **Explore table items**
4. View all analyses with timestamps and AI-generated insights

Each item contains:
- `repo_name` (Partition Key)
- `commit_id` (Sort Key)
- `timestamp` (ISO 8601 format)
- `analysis` (Full AI-generated report)
- `code_snippet` (If provided)

## 🎯 Key Technical Achievements

✅ **Full AWS Integration**: Seamless orchestration across 4 AWS services  
✅ **Production-Ready API**: CORS-enabled, error-handled, and documented  
✅ **AI-Powered Analysis**: Real generative AI using Amazon Bedrock  
✅ **Persistent Storage**: Historical tracking in DynamoDB  
✅ **Zero Dependencies**: Built using only Python standard library  
✅ **Constraint-Driven Innovation**: Successful deployment despite workshop restrictions  

## 🚀 Future Enhancements

- **GET Endpoint**: Retrieve historical analyses by repository
- **Pagination**: Handle large result sets from DynamoDB
- **Authentication**: Add Amazon Cognito for user management
- **Batch Processing**: Queue multiple repositories with SQS
- **Frontend Hosting**: Deploy static website to S3 + CloudFront
- **Multi-Model Analysis**: Compare insights from different Bedrock models
- **GitHub Webhooks**: Auto-analyze on new commits

## 👥 Team & License

**CodebaseGuru Team**

This project was built for the AWS Workshop Studio Hackathon to demonstrate practical serverless architecture and AI integration skills under real-world constraints.

**License**: MIT (Demonstration/Educational Project)

---

**Built with**: AWS Lambda • API Gateway • Bedrock • DynamoDB • Python • GitHub API

**Powered by**: Amazon Bedrock (Mistral 7B Instruct)