# 🤖 CodebaseGuru

An AI-powered code analysis agent built with AWS serverless technologies. CodebaseGuru uses Amazon Bedrock's Llama 3 model to provide intelligent insights on GitHub repositories and code snippets.

## 🏆 Hackathon Project

This project was built for a hackathon using AWS Workshop Studio with restricted permissions. Due to environment constraints, the infrastructure was deployed manually through the AWS Console rather than using Infrastructure as Code tools.

## 🏗️ Architecture

```
User Interface (HTML/JS)
        ↓
API Gateway (REST API)
        ↓
AWS Lambda (OrchestratorLambda)
        ↓
    ┌───┴───┐
    ↓       ↓
Amazon    Amazon
Bedrock   DynamoDB
(Llama3)  (RepoInsights)
```

### Components

- **Frontend**: Single-page application (`index.html`) with vanilla JavaScript
- **API Gateway**: REST API endpoint for receiving analysis requests
- **AWS Lambda**: Orchestrates the analysis workflow
- **Amazon Bedrock**: Provides AI-powered code analysis using `meta.llama3-8b-instruct-v1:0`
- **Amazon DynamoDB**: Stores analysis results persistently

## 🚀 Manual Deployment

Due to AWS Workshop Studio restrictions (no CDK, CloudShell, or IAM policy modifications), this project was deployed entirely through the AWS Console.

### Prerequisites

- AWS Workshop Studio account with access to:
  - Lambda
  - API Gateway
  - DynamoDB
  - Bedrock
- Pre-existing IAM role: `lambda-iam-role-cfn-ImageEditBackendRole-G68zNHL3jbn3` (with necessary permissions)

### Deployment Steps

#### 1. Create DynamoDB Table

1. Navigate to **DynamoDB Console**
2. Click **Create table**
3. Configure:
   - **Table name**: `RepoInsights`
   - **Partition key**: `repo_name` (String)
   - **Sort key**: `commit_id` (String)
4. Use default settings for other options
5. Click **Create table**

#### 2. Create Lambda Function

1. Navigate to **Lambda Console**
2. Click **Create function**
3. Configure:
   - **Function name**: `OrchestratorLambda`
   - **Runtime**: Python 3.9 or higher
   - **Execution role**: Use existing role → Select `lambda-iam-role-cfn-ImageEditBackendRole-G68zNHL3jbn3`
4. Click **Create function**
5. In the Code editor, replace the default code with the Lambda function code (see `lambda_function.py`)
6. Ensure the **Handler** is set to `lambda_function.handler`
7. Click **Deploy**

#### 3. Create API Gateway

1. Navigate to **API Gateway Console**
2. Click **Create API** → Choose **REST API** (not private)
3. Configure:
   - **API name**: `CodebaseGuruAPI`
   - **Endpoint type**: Regional
4. Click **Create API**
5. Create a POST method:
   - Click **Actions** → **Create Method** → Select **POST**
   - **Integration type**: Lambda Function
   - **Lambda Function**: `OrchestratorLambda`
   - Enable **Lambda Proxy Integration**
   - Click **Save**
6. Enable CORS:
   - Click **Actions** → **Enable CORS**
   - Accept defaults and confirm
7. Deploy the API:
   - Click **Actions** → **Deploy API**
   - **Deployment stage**: Create new stage named `prod`
   - Click **Deploy**
8. Note the **Invoke URL** (e.g., `https://ph5c7m0o89.execute-api.us-east-1.amazonaws.com/prod/`)

#### 4. Deploy Frontend

1. Save the `index.html` file locally
2. Open it in any web browser (no hosting required for demo)
3. The frontend will communicate directly with your API Gateway endpoint

## 💻 Usage

### Using the Frontend

1. Open `index.html` in a web browser
2. Enter a GitHub repository URL (e.g., `https://github.com/username/repo`)
3. Optionally, paste a code snippet for specific analysis
4. Click **"Analyze Repository"**
5. Wait for the AI analysis to complete
6. View the results displayed on the page

### Using the API Directly

#### Request

```bash
POST https://ph5c7m0o89.execute-api.us-east-1.amazonaws.com/prod/
Content-Type: application/json

{
  "repo_name": "username/repository",
  "commit_id": "abc123",
  "code_snippet": "def hello():\n    print('Hello World')"
}
```

#### Response

```json
{
  "message": "Analysis complete",
  "repo_name": "username/repository",
  "commit_id": "abc123",
  "analysis": "[AI-generated code analysis]"
}
```

### PowerShell Example

```powershell
Invoke-RestMethod -Uri "https://ph5c7m0o89.execute-api.us-east-1.amazonaws.com/prod/" `
  -Method Post `
  -Body '{"repo_name":"my-repo","commit_id":"test-001","code_snippet":"function test() { return true; }"}' `
  -ContentType "application/json"
```

## 🔍 Viewing Stored Results

1. Navigate to **DynamoDB Console**
2. Select the **RepoInsights** table
3. Click **"Explore table items"**
4. View all stored analyses with their timestamps, AI insights, and metadata

## 🛠️ Lambda Function Code

The Lambda function (`lambda_function.py`) performs the following:

1. Parses incoming API Gateway events
2. Validates required fields (`repo_name`, `commit_id`)
3. Constructs a prompt for the Bedrock AI model
4. Invokes `meta.llama3-8b-instruct-v1:0` for code analysis
5. Stores the analysis results in DynamoDB
6. Returns a formatted JSON response

Key features:
- Proper error handling and logging
- API Gateway event parsing
- Bedrock Llama 3 prompt formatting
- DynamoDB item storage with proper key structure
- CORS-enabled responses

## 🚧 Known Limitations

- **Workshop Environment**: Built in AWS Workshop Studio with restricted permissions
- **No IaC**: Cannot use CDK or CloudFormation due to IAM restrictions
- **Testing**: Cannot use Lambda's built-in "Test" button (insufficient permissions)
- **Manual Deployment**: All resources created through AWS Console

## 🎯 Future Enhancements

- Add GET endpoint to retrieve past analyses
- Implement pagination for DynamoDB results
- Add authentication with Amazon Cognito
- Integrate with GitHub API for automatic repository fetching
- Deploy frontend to S3 with CloudFront
- Add more AI models for different analysis types
- Implement caching for frequently analyzed repositories

## 📝 License

This is a hackathon project built for demonstration purposes.

## 🙏 Acknowledgments

- Built during AWS Workshop Studio hackathon
- Powered by Amazon Bedrock's Llama 3 model
- Serverless architecture using AWS Lambda, API Gateway, and DynamoDB