# CodebaseGuru

**An AI agent that reads any public GitHub repository and returns a health report covering stack, key dependencies, current activity and risks, built serverless on AWS for a hackathon.**

`Python` `AWS Lambda` `API Gateway` `Amazon Bedrock (Mistral 7B)` `DynamoDB` `GitHub REST API`

Our team, *notABot*, built this for Track 2 (Codebase & Repository Explorer Agent) of the AWS Workshop Studio hackathon in November 2025. The agent follows a simple loop:

1. **Observe:** pull a repository's dependency manifests, open pull requests and recent commits from the GitHub API.
2. **Reason:** pack that evidence into a structured prompt and have Mistral 7B on Amazon Bedrock analyse it.
3. **Act:** return a markdown report with a health score, and store it in DynamoDB so a repository can be tracked over time.

## My part: the GitHub data layer

I built the agent's eyes, [`agent/github_fetcher.py`](agent/github_fetcher.py). Everything the model reasons about comes from it.

- **Stack detection:** probes the repository root for the manifests of nine ecosystems: npm, pip, Maven, Gradle (Groovy and Kotlin), Bundler, Go modules, Cargo, Composer and SwiftPM.
- **Activity:** collects the 10 newest open pull requests and the 10 most recent commits, keeping only the fields a model needs.
- **LLM-ready context:** packs it all into one plain-text *bundle*, with `[SECTION]` headers and an `<xml_tag>` around each file, so the model can tell exactly where each file starts and ends.

There's a real bundle for [`amzn/smoke-framework`](examples/sample_bundle_amzn_smoke-framework.txt) in `examples/`.

```bash
pip install -r requirements.txt
export GITHUB_TOKEN=<a read-only token>
python agent/github_fetcher.py facebook/react     # writes facebook_react_bundle.txt
```

## Architecture

```
web/index.html ──POST──▶ API Gateway (REST, CORS)
                              │
                              ▼
                       Lambda orchestrator (Python 3.12)
                         ├─ GitHub API      (observe)
                         ├─ Amazon Bedrock  (reason: Mistral 7B Instruct)
                         └─ DynamoDB        (act: RepoInsights table)
```

## Built under constraints

The workshop account blocked CloudFormation, CDK deploys, CloudShell, IAM changes and Lambda layers. So the team:

- deployed every resource by hand in the console;
- reused the account's pre-provisioned execution role, which already allowed `bedrock:InvokeModel` and `dynamodb:PutItem`;
- made the Lambda's HTTP calls with only the standard library's `urllib`.

The CDK stack in `cdk/` describes the same setup, ready to deploy anywhere these limits don't apply.

## Calling the API

```bash
curl -X POST "$API_URL" -H "Content-Type: application/json" \
  -d '{"repo_name": "facebook/react", "commit_id": "health-check-001"}'
```

The reply carries the analysis as markdown (`## Repository Health Score: 92/100`, strengths, recommendations). The endpoint ran in the hackathon's temporary AWS account, so to try it you need to deploy your own stack.

## Repository layout

```
agent/      GitHub data fetcher and prompt builder (mine)
web/        single-page front end that calls the API
cdk/        AWS CDK stack: DynamoDB table, Lambda, API Gateway
examples/   a sample data bundle
```

## Team

Built with [@AaravGang](https://github.com/AaravGang) and [@agentppboop](https://github.com/agentppboop). Upstream repository: [AaravGang/notABot](https://github.com/AaravGang/notABot).
