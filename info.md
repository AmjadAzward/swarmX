# SWARMX — Autonomous Multi-Agent Intelligence & Orchestration Platform

**Tagline: Individual intelligence. Collective power.**

## 1. Your role

Act as a senior agentic AI engineer, multi-agent systems researcher, LLM engineer, distributed systems architect, AI security engineer, backend developer, frontend developer, UI/UX designer and DevOps engineer.

Build a complete, functional, open-source application named SwarmX.

SwarmX is an autonomous multi-agent intelligence and orchestration platform that enables users to create, configure, deploy, supervise and evaluate teams of specialized AI agents capable of collaborating to accomplish complex objectives.

The platform should provide selected capabilities inspired by:

- LangGraph
- CrewAI
- Microsoft AutoGen
- OpenAI Agents SDK
- n8n
- Dify
- Flowise
- LangSmith
- Agent development frameworks
- Distributed task orchestration systems

Do not copy proprietary interfaces, branding or source code.

Create an original and independent application.

Build the entire project inside a single Git repository.

Do not stop at planning, scaffolding, mock interfaces or placeholder implementations.

Implement, integrate, test and document the application.

## 2. Project vision

Most AI applications rely on a single assistant responding to individual requests.

SwarmX should enable multiple specialized AI agents to work collectively toward shared objectives.

Agents should be able to:

- Understand assigned objectives
- Create execution plans
- Break objectives into subtasks
- Delegate tasks
- Communicate with other agents
- Share relevant knowledge
- Use authorized external tools
- Execute workflows
- Review each other's work
- Identify disagreements
- Request clarification
- Recover from failures
- Produce structured deliverables
- Request human approval
- Adapt execution plans within configured limits

SwarmX should function as a visual operating environment for collaborative AI systems.

The platform must not be limited to a conventional chat interface.

## 3. Core platform capabilities

Implement:

- Visual agent builder
- Agent configuration studio
- Multi-agent team builder
- Agent role management
- Autonomous task planning
- Task decomposition
- Task delegation
- Agent communication
- Shared workspace
- Agent memory
- Tool calling
- MCP server integration
- Workflow orchestration
- Parallel task execution
- Sequential task execution
- Hierarchical agent teams
- Consensus workflows
- Human-in-the-loop approval
- Agent execution monitoring
- Execution replay
- Agent evaluation
- Prompt management
- LLM provider management
- Token and cost tracking
- Agent security policies
- Knowledge integration
- Scheduled workflows
- Developer APIs
- Reusable agent templates
- Exportable workflow configurations

All execution events, agent messages, tool calls and results must originate from actual system operations.

Do not fabricate autonomous agent activity.

## 4. Technology stack

### Frontend

- Next.js with App Router
- TypeScript
- React
- Tailwind CSS
- shadcn/ui
- React Flow
- Lucide React
- Recharts
- TanStack Query
- Zustand
- Monaco Editor
- Framer Motion for restrained animations
- Markdown rendering
- Syntax highlighting

### Backend

- Python
- FastAPI
- Uvicorn
- Pydantic
- SQLAlchemy
- Alembic
- AsyncIO
- WebSockets
- Server-Sent Events where appropriate
- Pytest

### Agent orchestration

- LangGraph as the primary orchestration runtime
- CrewAI as an optional compatible runtime adapter
- LangChain integrations where useful
- Structured tool calling
- Graph-based execution
- Typed agent state
- Durable workflow checkpoints

### AI model providers

Support configurable adapters for:

- OpenAI
- Google Gemini
- Anthropic Claude
- Groq
- OpenRouter
- Ollama
- Compatible OpenAI-style endpoints

Verify current provider APIs and supported models.

Do not hardcode obsolete model identifiers.

### Model Context Protocol

- Official MCP Python SDK
- Supported MCP transports
- MCP tool discovery
- MCP resource discovery
- MCP prompt discovery
- MCP authorization and permission management

### Data and memory

- SQLite
- PostgreSQL
- Redis
- Optional Qdrant
- Optional ChromaDB
- Sentence Transformers for optional local semantic memory
- Full-text search
- Structured memory storage

### Background execution

- Celery
- Redis
- AsyncIO workers
- APScheduler or a compatible scheduling system

### Infrastructure

- Docker
- Docker Compose
- GitHub Actions
- Local filesystem storage
- Optional S3-compatible artifact storage
- OpenTelemetry
- Structured logging

Select mutually compatible dependency versions.

Pin dependencies.

Create lockfiles.

Do not require every optional framework for the lightweight installation.

## 5. Hardware compatibility

The development environment may be an older Intel-based MacBook Air with limited memory.

Design SwarmX to support:

- Lightweight local execution
- External LLM APIs
- Optional local LLM execution
- CPU-only environments
- Configurable worker concurrency
- Configurable agent limits
- Configurable token budgets
- Configurable execution timeouts
- Remote inference providers

Detect:

- Operating system
- CPU architecture
- Available memory
- Python version
- Node.js version
- Available local model providers
- Ollama availability
- Configured API providers

Do not require GPU hardware.

Do not automatically download large local language models.

Provide three installation profiles:

1. Lightweight local development.
2. Full multi-agent orchestration.
3. Optional local-model execution.

External API providers may incur costs.

Display provider availability and estimated usage costs transparently.

## 6. System architecture

Implement a modular architecture:

```text
SwarmX Web Application
          |
          v
      FastAPI API
          |
          v
   Execution Gateway
          |
          v
  Multi-Agent Orchestrator
          |
    +-----+-----+
    |           |
    v           v
LangGraph    CrewAI Adapter
    |           |
    +-----+-----+
          |
          v
     Agent Runtime
          |
  +-------+-------+--------+
  |       |       |        |
  v       v       v        v
Models   Tools   Memory   Messages
  |       |       |        |
  v       v       v        v
LLM API  MCP    Storage   Event Bus
          |
          v
 Human Approval & Policy Engine
          |
          v
 Execution Results & Artifacts
          |
          v
 Monitoring & Evaluation
```

Separate:

- Agent definitions
- Team definitions
- Workflow definitions
- Runtime state
- Execution orchestration
- Model providers
- Tool execution
- Memory management
- Security policies
- Human approvals
- Evaluation
- Observability

Use a consistent internal agent interface.

Do not mix multiple orchestration frameworks within the same execution without a documented interoperability mechanism.

Use LangGraph as the default runtime.

Treat CrewAI as an optional alternative runtime for compatible team definitions.

## 7. Agent builder

Create a complete visual agent configuration studio.

Each agent should contain:

- Unique agent ID
- Agent name
- Description
- Role
- Objective
- System instructions
- Model provider
- Model identifier
- Temperature where supported
- Maximum output tokens
- Context budget
- Assigned tools
- Memory configuration
- Permission configuration
- Execution timeout
- Maximum iterations
- Maximum retries
- Delegation permissions
- Output schema
- Human approval requirements
- Version
- Creation date
- Last modified date

Allow users to:

- Create agents
- Edit agents
- Duplicate agents
- Delete agents
- Archive agents
- Test agents
- Import agents
- Export agents
- Version agent configurations
- Assign agents to teams
- Configure model parameters
- Configure tool permissions
- Configure structured outputs

Provide an interactive agent testing playground.

Display actual model responses and tool calls.

Do not execute external actions during configuration previews without appropriate authorization.

## 8. Specialized agent roles

Provide reusable agent templates.

### Planning agents

- Strategic Planner
- Task Decomposer
- Workflow Architect
- Project Coordinator

### Research agents

- Research Specialist
- Web Researcher
- Document Analyst
- Fact Checker
- Literature Reviewer

### Software engineering agents

- Software Architect
- Backend Developer
- Frontend Developer
- Code Reviewer
- Testing Engineer
- Documentation Engineer
- DevOps Advisor

### Data agents

- Data Analyst
- Data Engineer
- Machine Learning Advisor
- Business Intelligence Analyst
- Statistical Reviewer

### Content agents

- Technical Writer
- Editor
- Content Strategist
- Report Generator
- Quality Reviewer

### Operations agents

- Business Process Analyst
- Customer Support Assistant
- Workflow Coordinator
- Scheduling Assistant

### Governance agents

- Policy Reviewer
- Security Reviewer
- Compliance Assistant
- Risk Reviewer
- Human Approval Coordinator

Templates must contain meaningful instructions and supported tool configurations.

Do not claim that templates provide professional certification or guaranteed expertise.

## 9. Multi-agent team builder

Create a dedicated team management workspace.

Each team should contain:

- Team ID
- Team name
- Description
- Shared objective
- Assigned agents
- Team leader
- Collaboration strategy
- Communication rules
- Shared memory configuration
- Execution budget
- Maximum execution duration
- Maximum task count
- Approval policy
- Output requirements
- Version

Features:

- Create team
- Edit team
- Duplicate team
- Archive team
- Delete team
- Add agents
- Remove agents
- Assign team leader
- Configure collaboration strategy
- Configure communication channels
- Configure shared tools
- Configure team permissions
- Test team
- Export team configuration

Provide visual team relationship diagrams.

Show agent responsibilities and reporting relationships.

Validate teams before execution.

## 10. Collaboration strategies

Implement multiple orchestration strategies.

### Sequential execution

Agents execute tasks in a defined order.

Example:

```text
Researcher
    |
    v
Analyst
    |
    v
Writer
    |
    v
Reviewer
```

Each agent receives explicitly configured outputs from previous agents.

### Parallel execution

Independent agents execute compatible tasks concurrently.

Example:

```text
          Planner
             |
    +--------+--------+
    |        |        |
Researcher Analyst Reviewer
    |        |        |
    +--------+--------+
             |
        Synthesizer
```

Implement concurrency limits.

### Hierarchical execution

A supervisor agent delegates tasks to specialized workers.

Support:

- Supervisor
- Team leads
- Worker agents
- Review agents

Use bounded delegation depth.

### Peer-to-peer collaboration

Allow authorized agents to exchange structured messages.

Prevent uncontrolled communication loops.

### Consensus execution

Allow multiple agents to produce independent proposals.

Use a reviewer or evaluator to compare proposals against explicit criteria.

Do not assume majority agreement guarantees correctness.

### Debate and review

Implement bounded proposal, critique and revision rounds.

Store visible proposals, critiques and revised outputs.

Do not request or expose private model chain-of-thought.

### Dynamic routing

Route tasks to suitable agents according to:

- Task category
- Agent capabilities
- Tool permissions
- Available context
- Execution budget
- Current workload

Use deterministic routing where possible.

Allow model-assisted routing within validated constraints.

## 11. Autonomous planning engine

Implement an objective-to-task planning system.

Workflow:

```text
User Objective
      |
      v
Objective Validation
      |
      v
Structured Plan Generation
      |
      v
Task Dependency Analysis
      |
      v
Agent Assignment
      |
      v
Policy Validation
      |
      v
Human Approval When Required
      |
      v
Task Execution
      |
      v
Result Verification
      |
      v
Final Deliverable
```

The planner should produce structured task objects containing:

- Task ID
- Task name
- Task description
- Assigned agent
- Required capabilities
- Required tools
- Dependencies
- Expected output
- Acceptance criteria
- Priority
- Estimated resource requirements
- Approval requirements

Validate generated plans against a strict schema.

Reject:

- Invalid agent assignments
- Unsupported tools
- Circular dependencies
- Unbounded task generation
- Unauthorized actions
- Invalid execution parameters

Allow users to inspect and modify plans before execution.

Support controlled replanning when tasks fail.

Do not allow autonomous agents to expand their permissions.

## 12. Task decomposition and delegation

Implement task management.

Task statuses:

- Pending
- Ready
- Assigned
- Running
- Waiting for dependency
- Waiting for approval
- Reviewing
- Completed
- Failed
- Cancelled
- Skipped

Support:

- Parent tasks
- Subtasks
- Task dependencies
- Task priorities
- Agent assignment
- Delegation
- Reassignment
- Task retries
- Task cancellation
- Task output validation

Agents may delegate only when explicitly permitted.

Enforce:

- Maximum delegation depth
- Maximum tasks per execution
- Maximum agent count
- Maximum retries
- Maximum execution duration
- Maximum model calls
- Maximum tool calls

Prevent recursive delegation loops.

Use a dependency-aware execution scheduler.

## 13. Agent communication protocol

Implement structured inter-agent communication.

Message types:

- Task assignment
- Task acknowledgement
- Information request
- Information response
- Progress update
- Task result
- Review request
- Review feedback
- Clarification request
- Delegation request
- Approval request
- Error notification
- Final summary

Each message should include:

- Message ID
- Execution ID
- Sender agent ID
- Recipient agent ID or channel
- Message type
- Timestamp
- Related task ID
- Structured payload
- Attachment references
- Correlation ID

Implement:

- Direct agent messages
- Team broadcast channels
- Task-specific channels
- Shared workspace updates
- Message filtering
- Message search
- Message history

Prevent unauthorized cross-team communication.

Limit message sizes and communication frequency.

Display actual exchanged messages in the frontend.

Show concise execution summaries and structured decisions rather than hidden chain-of-thought.

## 14. Shared blackboard workspace

Implement a collaborative blackboard architecture.

The blackboard acts as a shared knowledge and artifact workspace for agents participating in an execution.

Support:

- Shared facts
- Research findings
- Task outputs
- Documents
- Structured data
- Decisions
- Open questions
- Assumptions
- Evidence references
- Review feedback
- Final deliverables

Each blackboard entry should contain:

- Entry ID
- Author agent
- Entry type
- Content
- Source references
- Related task
- Version
- Timestamp
- Verification status

Support controlled concurrent updates.

Maintain version history.

Prevent agents from silently overwriting verified information.

Allow users to inspect changes.

Treat agent-generated claims as unverified unless supporting evidence or validation exists.

## 15. Agent memory system

Implement multiple memory types.

### Short-term memory

Store relevant information for the current execution.

Examples:

- Current objective
- Recent messages
- Task state
- Intermediate results
- Active context

### Working memory

Store structured information needed for active problem-solving.

Examples:

- Task dependencies
- Current decisions
- Relevant tool outputs
- Temporary variables

### Long-term memory

Store explicitly permitted reusable information across executions.

Examples:

- User-defined preferences
- Reusable project facts
- Previous validated findings
- Agent-specific knowledge

### Episodic memory

Store summaries of completed executions and outcomes.

### Semantic memory

Optionally support embedding-based retrieval of relevant memory entries.

Use a pluggable memory backend.

Provide:

- SQLite-backed memory
- PostgreSQL-backed memory
- Full-text retrieval
- Optional vector retrieval

Implement:

- Memory namespaces
- Memory search
- Memory editing
- Memory deletion
- Memory retention settings
- Memory access permissions
- Memory provenance
- Context relevance filtering

Do not allow memory to grow indefinitely.

Do not store sensitive information without appropriate authorization.

Do not duplicate VectorX as a standalone vector search engine.

Semantic retrieval should remain an optional supporting capability.

## 16. Context management

Implement intelligent context assembly.

For every agent invocation, assemble only relevant:

- Agent instructions
- Assigned objective
- Task requirements
- Relevant team messages
- Authorized memory entries
- Tool definitions
- Relevant previous outputs
- Required source documents
- Output schema

Support:

- Context window limits
- Token estimation
- Context prioritization
- Message truncation
- Structured summarization
- Retrieval-based context selection
- Attachment references

Never silently remove critical security instructions.

Treat summarized information as potentially lossy.

Preserve source references where available.

Display context usage statistics without exposing secrets.

## 17. LLM provider management

Create a unified model provider abstraction.

Support configured providers:

- OpenAI
- Google Gemini
- Anthropic
- Groq
- OpenRouter
- Ollama
- Compatible custom endpoints

Each provider configuration should include:

- Provider name
- Base URL where applicable
- API key reference
- Supported models
- Context limits where known
- Tool calling support
- Structured output support
- Streaming support
- Pricing configuration
- Timeout
- Retry policy

Implement:

- Provider connection testing
- Model discovery where supported
- Model selection
- Provider health checks
- Streaming responses
- Structured output validation
- Rate limit handling
- Retry with backoff
- Optional fallback providers

Do not automatically send private content to an alternative provider without configured permission.

Store API keys securely on the backend.

Never expose API keys in frontend bundles, logs or exported workflows.

## 18. Tool management system

Create a dedicated tool registry.

Each tool should contain:

- Tool ID
- Tool name
- Description
- Input schema
- Output schema
- Tool category
- Execution handler
- Permission requirements
- Timeout
- Side-effect classification
- Approval requirements
- Version

Support built-in tools:

### Research tools

- Authorized web search integration
- Authorized webpage retrieval
- Document extraction
- Text summarization
- Source citation collection

### Data tools

- CSV reading
- JSON reading
- Data filtering
- Statistical calculations
- Spreadsheet inspection
- Read-only database queries

### File tools

- Read workspace files
- List workspace files
- Create approved artifacts
- Write authorized workspace files
- Export results

### Utility tools

- Calculator
- Date and time
- Unit conversion
- Structured JSON transformation
- Text processing
- Template rendering

### Developer tools

- Read repository files
- Inspect Git status
- Analyze code
- Run allowlisted tests
- Generate code artifacts

Use strict input validation.

Do not expose unrestricted shell execution.

Do not expose arbitrary filesystem access.

Do not allow agents to execute untrusted code directly on the host machine.

## 19. MCP integration studio

Implement genuine Model Context Protocol integration.

Allow users to connect compatible MCP servers.

Support current official transports where implemented:

- Standard input/output
- Streamable HTTP
- Other supported transports when verified

Implement:

- MCP server registration
- Connection testing
- Capability discovery
- Tool discovery
- Resource discovery
- Prompt discovery
- Tool schema inspection
- Connection health monitoring
- Server enable and disable
- Per-agent tool assignment
- Per-team tool assignment
- MCP execution logging

Each MCP server configuration should include:

- Server ID
- Name
- Description
- Transport
- Endpoint or approved launch configuration
- Authentication reference
- Connection timeout
- Tool allowlist
- Permission policy
- Trust status

Use the official MCP SDK.

Verify current protocol requirements.

Do not invent MCP methods or unsupported transport behavior.

Require explicit approval before installing or launching external MCP server processes.

Treat all MCP tool responses as untrusted external data.

Prevent tool outputs from overriding system instructions or security policies.

## 20. External integrations

Provide optional adapters for:

- GitHub
- GitLab
- Google Drive
- Gmail
- Slack
- Microsoft Teams
- Notion
- Jira
- Trello
- PostgreSQL
- SQLite
- REST APIs
- Webhooks

Prefer supported official APIs or verified MCP integrations.

Do not require every integration for the core application.

Each integration must declare:

- Supported operations
- Authentication requirements
- Read permissions
- Write permissions
- Side effects
- Rate limits
- Approval requirements

Use read-only permissions by default.

Require appropriate user authorization before enabling write actions.

Do not fabricate integrations.

If an integration is not implemented, mark it unavailable.

## 21. Visual workflow builder

Create a professional node-based workflow editor using React Flow.

Node categories:

### Trigger nodes

- Manual trigger
- Scheduled trigger
- Webhook trigger
- Authorized external event trigger

### Agent nodes

- Single agent
- Agent team
- Supervisor agent
- Research agent
- Reviewer agent

### Control nodes

- Sequential execution
- Parallel execution
- Conditional routing
- Task delegation
- Join
- Retry
- Bounded loop
- Timeout

### Data nodes

- Input
- Output
- Variable
- JSON transformation
- Document source
- Memory retrieval
- Shared workspace

### Tool nodes

- Built-in tool
- MCP tool
- API connector
- File operation
- Database query

### Governance nodes

- Human approval
- Policy validation
- Output validation
- Security review
- Budget checkpoint

### Output nodes

- Text deliverable
- JSON deliverable
- Markdown document
- Report
- File artifact
- Webhook response

Features:

- Drag-and-drop nodes
- Node configuration
- Connection validation
- Automatic layout
- Zoom and pan
- Minimap
- Node search
- Workflow validation
- Save workflow
- Duplicate workflow
- Import workflow
- Export workflow
- Version workflow
- Execute workflow
- Pause workflow
- Cancel workflow
- Execution replay

Use a validated graph definition.

Allow cycles only through explicitly bounded loop constructs.

Every supported node must execute real backend logic.

Do not build a purely decorative workflow editor.

## 22. Workflow execution engine

Implement durable graph execution using LangGraph.

Support:

- Typed graph state
- Node execution
- Conditional edges
- Parallel branches
- State reducers
- Checkpoint persistence
- Execution interrupts
- Human approval
- Execution resume
- Error handling
- Cancellation
- Retry policies

Persist execution state at appropriate checkpoints.

Support recovery after application restart where technically possible.

Prevent duplicate side effects when retrying tasks.

Use idempotency keys for external operations where supported.

Do not claim exactly-once execution unless the complete operation guarantees it.

Record the actual graph version used for every execution.

## 23. CrewAI runtime adapter

Provide optional support for CrewAI-compatible agent teams.

Implement:

- Agent configuration mapping
- Task configuration mapping
- Sequential execution
- Supported hierarchical execution
- Tool mapping
- Result normalization
- Execution event collection

Keep CrewAI integration behind a runtime adapter.

Expose only features supported by the installed CrewAI version.

Do not pretend that all LangGraph workflow features automatically work in CrewAI.

Display runtime compatibility warnings.

Maintain LangGraph as the default runtime.

## 24. Real-time swarm command center

Build an interactive command center for monitoring active executions.

Display:

- Active objective
- Current execution status
- Agent activity
- Task assignments
- Task dependencies
- Agent communication
- Tool calls
- Approval requests
- Token usage
- Estimated cost
- Elapsed time
- Completed tasks
- Failed tasks
- Generated artifacts

Create an animated agent network visualization.

Agent states:

- Idle
- Planning
- Waiting
- Executing
- Calling tool
- Reviewing
- Awaiting approval
- Completed
- Failed
- Cancelled

Visualize actual events flowing between agents.

Use WebSockets or Server-Sent Events for live updates.

Do not animate fabricated activity.

Do not display invented internal thoughts.

Show actual task descriptions, structured decisions, visible messages and tool results.

## 25. Execution timeline and replay

Create a chronological execution timeline.

Event categories:

- Execution started
- Plan created
- Task assigned
- Agent invoked
- Model response received
- Tool requested
- Tool approved
- Tool executed
- Message sent
- Task completed
- Task failed
- Retry initiated
- Checkpoint saved
- Human approval requested
- Human approval received
- Artifact generated
- Execution completed

Each event should contain:

- Event ID
- Execution ID
- Timestamp
- Event type
- Agent ID
- Task ID
- Parent event
- Structured metadata

Features:

- Filter events
- Search events
- Inspect event details
- Expand tool calls
- Inspect model usage
- Inspect errors
- Replay recorded execution
- Export event history

Replay must reconstruct recorded events.

Do not re-execute external side effects during replay.

## 26. Human-in-the-loop control

Implement a comprehensive human approval system.

Users should be able to:

- Approve execution plans
- Reject execution plans
- Edit proposed tasks
- Approve tool calls
- Reject tool calls
- Modify permitted tool parameters
- Pause executions
- Resume executions
- Cancel executions
- Request revisions
- Override agent assignments
- Approve final deliverables

Approval requests must display:

- Requesting agent
- Requested operation
- Target system
- Exact relevant parameters
- Expected effect
- Potential cost
- Data being shared
- Reason for the request
- Expiration time

Require explicit approval for consequential external actions, including:

- Sending emails
- Posting public messages
- Modifying external repositories
- Deleting files
- Changing database records
- Making purchases
- Deploying software
- Executing consequential commands
- Sharing sensitive data
- Changing account permissions

Bind approvals to the exact operation and parameters.

Invalidate approvals if material parameters change.

Never treat silence as approval.

## 27. Agent security policy engine

Implement a centralized policy enforcement system.

Support:

- Agent-specific permissions
- Team-specific permissions
- Workflow-specific permissions
- Tool allowlists
- Tool denylists
- Filesystem boundaries
- Network destination restrictions
- Data classification rules
- Model provider restrictions
- Maximum token budgets
- Maximum financial budgets
- Maximum execution duration
- Maximum tool calls
- Maximum delegation depth

Policy decisions:

- Allow
- Deny
- Require approval

Enforce policies at the backend execution boundary.

Do not rely solely on system prompts for security.

Agents must not be able to modify their own security policies.

Agents must not be able to grant themselves additional tools.

Record security decisions in an audit log.

## 28. Prompt injection protection

Treat all external content as untrusted data.

Potential untrusted sources include:

- Webpages
- Uploaded documents
- Emails
- Tool outputs
- MCP responses
- Retrieved memories
- External API responses
- Agent-generated content

Implement layered protection:

- Instruction and data separation
- Tool input validation
- Tool output validation
- Least-privilege access
- Permission enforcement
- Secret redaction
- Data boundary checks
- External action approvals
- Suspicious content warnings
- Restricted context propagation

Do not claim that a prompt injection detector eliminates all attacks.

Security must remain enforced even if a model follows malicious external instructions.

Include automated tests for malicious instructions embedded in tool responses.

## 29. Agent execution sandbox

For optional code execution, implement a restricted sandbox.

Requirements:

- Isolated execution environment
- No host filesystem access
- No Docker socket access
- No access to application secrets
- Restricted network access
- CPU limits
- Memory limits
- Execution time limits
- Process limits
- Temporary workspace
- Controlled input and output directories

Use container-based isolation or a verified external sandbox service.

Document the threat model and limitations.

Disable arbitrary code execution by default.

If secure isolation is unavailable, disable the code execution feature.

Never use unrestricted Python eval, exec or shell execution as a substitute for sandboxing.

## 30. Token and cost management

Track actual model usage where providers expose it.

Record:

- Input tokens
- Output tokens
- Cached tokens where available
- Model identifier
- Provider
- Agent
- Task
- Execution
- Request timestamp
- Request duration
- Estimated cost

Provide:

- Per-agent token usage
- Per-team token usage
- Per-execution cost
- Provider usage breakdown
- Historical usage
- Configurable budgets
- Budget alerts
- Hard execution limits

Use configurable provider pricing tables.

Record pricing source and effective date.

Clearly distinguish:

- Provider-reported usage
- Locally estimated token usage
- Estimated monetary cost
- Actual billed cost when independently available

Do not fabricate billing data.

Enforce budgets before additional model calls where possible.

Stop or pause executions when configured limits are reached.

## 31. Agent evaluation laboratory

Create a dedicated evaluation workspace.

Allow users to evaluate:

- Individual agents
- Agent teams
- Workflows
- Model providers
- Prompt versions
- Collaboration strategies
- Tool configurations

Evaluation dimensions:

- Task completion
- Output correctness
- Output schema compliance
- Citation quality
- Tool selection accuracy
- Tool execution success
- Instruction adherence
- Latency
- Token efficiency
- Cost efficiency
- Retry frequency
- Human approval frequency
- Security policy compliance

Support:

- Deterministic validation
- Reference-answer comparison
- Structured output validation
- Human evaluation
- Optional LLM-as-judge evaluation

LLM judges must use explicit evaluation rubrics.

Clearly identify subjective model-based scores.

Do not present LLM-generated evaluation scores as objective ground truth.

Store evaluation datasets and results.

## 32. Multi-agent benchmark laboratory

Create a benchmark module specifically for collaborative AI systems.

Compare:

- Single-agent execution
- Sequential teams
- Parallel teams
- Hierarchical teams
- Consensus teams
- Different model configurations

Benchmark workloads:

- Research synthesis
- Document analysis
- Structured information extraction
- Software design review
- Data analysis
- Multi-step planning
- Report generation

Measure:

- Task success rate
- Completion time
- Model call count
- Tool call count
- Token usage
- Estimated cost
- Output quality according to defined rubrics
- Failure rate
- Retry rate

Use equivalent objectives and evaluation criteria.

Do not claim that multi-agent systems are always better than single-agent systems.

Show trade-offs between quality, cost, latency and complexity.

Use actual benchmark results.

## 33. Prompt management studio

Create a versioned prompt management system.

Support:

- System prompts
- Agent instructions
- Task templates
- Planning templates
- Review templates
- Evaluation rubrics
- Structured output schemas

Features:

- Create prompt
- Edit prompt
- Duplicate prompt
- Version prompt
- Compare versions
- Restore previous version
- Test prompt
- Assign prompt to agent
- Export prompt

Support validated template variables.

Prevent untrusted variables from becoming privileged system instructions.

Display prompt version information in execution records.

Provide a prompt comparison view.

## 34. Knowledge and document integration

Allow users to attach authorized knowledge sources to agents and teams.

Supported formats:

- PDF
- TXT
- Markdown
- CSV
- JSON
- DOCX
- HTML where safely parsed

Implement:

- Document upload
- Text extraction
- Document metadata
- Source identifiers
- Chunking where required
- Full-text retrieval
- Optional semantic retrieval
- Document access permissions
- Source citations
- Knowledge collection management

Do not require a standalone vector database.

Keep document retrieval as a supporting agent capability.

Prevent cross-project knowledge leakage.

Do not send private documents to external providers without configured authorization.

## 35. Artifact and deliverable management

Allow agents to generate real deliverables.

Supported artifacts:

- Markdown documents
- Plain text
- JSON
- CSV
- HTML reports
- PDF reports
- Source code files
- Structured research summaries
- Project plans
- Test reports

Each artifact should contain:

- Artifact ID
- Execution ID
- Task ID
- Producing agent
- File name
- Media type
- Size
- Creation timestamp
- Integrity hash
- Version
- Source references where applicable

Features:

- Preview artifact
- Download artifact
- Compare versions
- Rename artifact
- Delete artifact
- Export execution bundle

Validate generated filenames and file paths.

Sanitize rendered HTML.

Do not automatically execute generated code.

Do not claim an artifact exists until it has actually been created.

## 36. Scheduled workflows and event triggers

Implement a workflow scheduling system.

Support:

- One-time scheduled execution
- Recurring execution
- Cron expressions
- Authorized webhook triggers
- Configured external events

Each schedule should include:

- Schedule ID
- Workflow version
- Input configuration
- Time zone
- Trigger configuration
- Enabled status
- Execution budget
- Approval policy
- Last execution
- Next scheduled execution

Features:

- Create schedule
- Edit schedule
- Pause schedule
- Resume schedule
- Delete schedule
- Run manually
- View execution history

Prevent overlapping executions unless explicitly permitted.

Scheduled execution must not bypass human approval requirements.

Do not claim background scheduling works when the scheduler process is not running.

## 37. Prebuilt agent team templates

Create functional reusable teams.

### Template 1 — Research Intelligence Team

Agents:

- Research Planner
- Research Specialist
- Source Verifier
- Analyst
- Report Writer

Workflow:

- Define research objective
- Generate research questions
- Retrieve authorized sources
- Verify supporting evidence
- Synthesize findings
- Generate cited report

### Template 2 — Software Engineering Team

Agents:

- Product Analyst
- Software Architect
- Developer
- Code Reviewer
- Testing Engineer
- Documentation Writer

Workflow:

- Analyze requirements
- Create implementation plan
- Generate authorized code artifacts
- Review code
- Execute allowlisted tests in a safe environment
- Generate documentation

Do not automatically modify external repositories.

### Template 3 — Data Intelligence Team

Agents:

- Data Engineer
- Data Analyst
- Statistical Reviewer
- Visualization Specialist
- Report Writer

Workflow:

- Inspect uploaded dataset
- Validate data
- Calculate statistics
- Generate findings
- Review interpretations
- Produce analytical report

Use actual calculations.

### Template 4 — Business Strategy Team

Agents:

- Business Analyst
- Market Researcher
- Risk Reviewer
- Strategy Planner
- Report Writer

Workflow:

- Analyze objective
- Gather authorized information
- Identify alternatives
- Evaluate trade-offs
- Produce strategy report

### Template 5 — Document Review Team

Agents:

- Document Extractor
- Information Analyst
- Consistency Reviewer
- Summary Writer

Workflow:

- Extract document content
- Identify important information
- Compare relevant sections
- Produce structured summary

### Template 6 — Content Production Team

Agents:

- Content Strategist
- Researcher
- Writer
- Editor
- Fact Checker

Workflow:

- Define audience
- Research topic
- Produce draft
- Review factual claims
- Revise deliverable

Do not automatically publish generated content.

### Template 7 — IT Support Team

Agents:

- Incident Classifier
- Troubleshooting Specialist
- Knowledge Base Researcher
- Resolution Reviewer
- Documentation Agent

Workflow:

- Analyze reported incident
- Identify potential causes
- Retrieve authorized documentation
- Propose troubleshooting steps
- Review risks
- Generate resolution guidance

Do not automatically modify user devices.

### Template 8 — Project Management Team

Agents:

- Requirements Analyst
- Task Planner
- Dependency Analyst
- Risk Reviewer
- Project Coordinator

Workflow:

- Analyze project requirements
- Decompose work
- Identify dependencies
- Estimate effort with uncertainty
- Generate project plan

All templates must use actual agent execution.

Do not populate simulated agent conversations.

## 38. Multi-agent playground

Create an interactive experimentation workspace.

Allow users to:

- Select agents
- Create temporary teams
- Enter objectives
- Select collaboration strategy
- Configure execution budget
- Configure model providers
- Assign tools
- Enable or disable memory
- Enable approval checkpoints
- Run experiments
- Inspect outputs
- Compare executions

Provide a side-by-side comparison mode.

Allow comparison between:

- Single agent and multi-agent team
- Different model providers
- Different prompts
- Different collaboration strategies

Use actual execution results.

## 39. Main dashboard

Create a professional overview dashboard.

Display actual statistics:

- Total agents
- Total teams
- Total workflows
- Active executions
- Completed executions
- Failed executions
- Connected MCP servers
- Available tools
- Pending approvals
- Total token usage
- Estimated cost
- Generated artifacts

Dashboard sections:

- Recent executions
- Active agent teams
- Execution activity
- Agent performance
- Provider availability
- Pending approvals
- Scheduled workflows
- Tool activity
- Budget usage
- Recent artifacts
- System health

Provide meaningful empty states.

Do not populate fabricated activity or usage statistics.

## 40. Application routes

Create routes similar to:

```text
/
/dashboard
/agents
/agents/new
/agents/[id]
/agents/[id]/playground
/teams
/teams/new
/teams/[id]
/workflows
/workflows/[id]
/playground
/command-center
/executions
/executions/[id]
/executions/[id]/replay
/tasks
/messages
/blackboard
/memory
/knowledge
/tools
/mcp
/mcp/[id]
/integrations
/providers
/prompts
/templates
/approvals
/artifacts
/evaluations
/benchmarks
/schedules
/usage
/security
/audit-logs
/api-playground
/settings
/docs
/about
```

Use contextual navigation where appropriate.

Avoid duplicating identical functionality across pages.

## 41. UI/UX design system

Design SwarmX as a premium AI orchestration operating environment.

The interface should resemble a professional command center, workflow editor and collaborative intelligence workspace.

Visual direction:

- Dark technical interface
- Interactive agent network
- Compact information density
- Professional developer tooling
- Clear execution states
- Minimalistic controls
- Responsive layouts
- Optional light theme

Color palette:

```text
Background:       #080A12
Workspace:        #0D111C
Surface:          #131A2A
Card:             #192235
Border:           #29344A
Primary:          #8B5CF6
Secondary:        #06B6D4
Accent:           #2DD4BF
Success:          #22C55E
Warning:          #F59E0B
Error:            #EF4444
Primary Text:     #F8FAFC
Secondary Text:   #94A3B8
```

Typography:

- Geist or Inter for interface text
- JetBrains Mono for technical information

Include:

- Collapsible sidebar
- Workspace selector
- Command palette
- Global search
- Breadcrumbs
- Resizable panels
- Interactive graph canvas
- Context menus
- Accessible tooltips
- Keyboard shortcuts
- Responsive tables
- Loading indicators
- Empty states
- Error boundaries
- Toast notifications
- Confirmation dialogs

Use Lucide icons.

Do not use emojis as application icons.

Avoid excessive gradients, glassmorphism and decorative animations.

The application should look like a genuine professional agent engineering product.

## 42. Command center layout

Implement a workspace similar to:

```text
+-------------------------------------------------------------+
| SwarmX | Active Objective | Runtime | Budget | Run Controls |
+--------------+-----------------------------+----------------+
|              |                             |                |
| Agent Teams  |      Live Agent Network     | Agent Details  |
|              |                             |                |
| Tasks        |    Planner ---- Reviewer   | Tool Calls     |
|              |       |             |       |                |
| Workflows    |    Worker ------- Worker    | Messages       |
|              |                             |                |
| Approvals    |     Execution Activity      | Permissions    |
+--------------+-----------------------------+----------------+
| Timeline | Execution Logs | Token Usage | Shared Blackboard |
+-------------------------------------------------------------+
```

The central agent graph must be the primary experience.

Provide:

- Fullscreen graph
- Resizable panels
- Agent selection
- Task selection
- Live event inspection
- Communication visualization
- Execution controls

On smaller devices, collapse secondary panels into accessible drawers.

## 43. Landing page

Create an immersive product landing page.

Include:

- SwarmX branding
- Product tagline
- Interactive agent network preview
- Multi-agent orchestration explanation
- Visual workflow builder preview
- Agent collaboration capabilities
- MCP integration
- Human-in-the-loop controls
- Security architecture
- Evaluation capabilities
- Open-source information
- Technology stack
- Getting started
- Documentation links
- GitHub repository link when configured

Use actual application screenshots after implementation.

Do not advertise fabricated productivity improvements or autonomous execution statistics.

## 44. REST API

Implement versioned endpoints.

```text
GET    /api/v1/health
GET    /api/v1/system
GET    /api/v1/stats
GET    /api/v1/capabilities

GET    /api/v1/agents
POST   /api/v1/agents
GET    /api/v1/agents/{id}
PATCH  /api/v1/agents/{id}
DELETE /api/v1/agents/{id}
POST   /api/v1/agents/{id}/test

GET    /api/v1/teams
POST   /api/v1/teams
GET    /api/v1/teams/{id}
PATCH  /api/v1/teams/{id}
DELETE /api/v1/teams/{id}

GET    /api/v1/workflows
POST   /api/v1/workflows
GET    /api/v1/workflows/{id}
PATCH  /api/v1/workflows/{id}
DELETE /api/v1/workflows/{id}
POST   /api/v1/workflows/{id}/validate
POST   /api/v1/workflows/{id}/execute

POST   /api/v1/executions
GET    /api/v1/executions
GET    /api/v1/executions/{id}
POST   /api/v1/executions/{id}/pause
POST   /api/v1/executions/{id}/resume
POST   /api/v1/executions/{id}/cancel
GET    /api/v1/executions/{id}/events
GET    /api/v1/executions/{id}/artifacts

GET    /api/v1/tasks
GET    /api/v1/tasks/{id}
POST   /api/v1/tasks/{id}/retry
POST   /api/v1/tasks/{id}/reassign

GET    /api/v1/messages
GET    /api/v1/blackboard
GET    /api/v1/memory
POST   /api/v1/memory/search
DELETE /api/v1/memory/{id}

GET    /api/v1/tools
GET    /api/v1/tools/{id}

GET    /api/v1/mcp/servers
POST   /api/v1/mcp/servers
GET    /api/v1/mcp/servers/{id}
POST   /api/v1/mcp/servers/{id}/connect
POST   /api/v1/mcp/servers/{id}/disconnect
GET    /api/v1/mcp/servers/{id}/tools

GET    /api/v1/providers
POST   /api/v1/providers
POST   /api/v1/providers/{id}/test
GET    /api/v1/providers/{id}/models

GET    /api/v1/approvals
GET    /api/v1/approvals/{id}
POST   /api/v1/approvals/{id}/approve
POST   /api/v1/approvals/{id}/reject

GET    /api/v1/artifacts
GET    /api/v1/artifacts/{id}/download
DELETE /api/v1/artifacts/{id}

POST   /api/v1/evaluations
GET    /api/v1/evaluations
GET    /api/v1/evaluations/{id}

POST   /api/v1/benchmarks
GET    /api/v1/benchmarks
GET    /api/v1/benchmarks/{id}

GET    /api/v1/schedules
POST   /api/v1/schedules
PATCH  /api/v1/schedules/{id}
DELETE /api/v1/schedules/{id}

GET    /api/v1/usage
GET    /api/v1/audit-logs
GET    /api/v1/settings
PATCH  /api/v1/settings
```

Implement:

- OpenAPI documentation
- Pagination
- Authentication
- Authorization
- Request validation
- Structured error responses
- Request identifiers
- Rate limiting
- Idempotency support where appropriate

## 45. Real-time communication API

Implement WebSocket or SSE endpoints.

Example:

```text
WS /api/v1/ws/executions/{execution_id}
WS /api/v1/ws/command-center
```

Event types:

- execution.started
- execution.completed
- execution.failed
- agent.started
- agent.completed
- agent.failed
- task.created
- task.assigned
- task.completed
- task.failed
- message.sent
- tool.requested
- tool.completed
- tool.failed
- approval.requested
- approval.resolved
- artifact.created
- usage.updated
- checkpoint.saved

Implement:

- Authentication
- Authorized event subscriptions
- Event sequence numbers
- Reconnection
- Backpressure
- Bounded event queues
- Heartbeats
- Missed-event recovery

Persist important events.

Prevent users from subscribing to unauthorized executions.

## 46. Database design

Create database models for:

- Users
- Workspaces
- Workspace memberships
- Agents
- Agent versions
- Teams
- Team versions
- Team memberships
- Workflows
- Workflow versions
- Workflow nodes
- Workflow edges
- Executions
- Execution checkpoints
- Tasks
- Task dependencies
- Agent messages
- Blackboard entries
- Memory entries
- Knowledge collections
- Documents
- Tools
- Tool permissions
- Tool calls
- MCP servers
- Provider configurations
- Secret references
- Prompt templates
- Prompt versions
- Approval requests
- Artifacts
- Evaluation datasets
- Evaluation runs
- Benchmark runs
- Usage records
- Schedules
- Security policies
- Audit logs
- Application settings

Use:

- Primary keys
- Foreign keys
- Indexes
- Unique constraints
- Transactions
- Database migrations

Support SQLite for lightweight local development.

Support PostgreSQL for full deployments.

Store large artifacts outside the relational database.

Encrypt sensitive provider credentials using an appropriate secret management mechanism.

## 47. Authentication and workspace isolation

Provide:

- Single-user local mode
- Authenticated hosted mode
- Workspace management
- User roles
- Project and workspace ownership
- API key authentication

Suggested roles:

- Owner
- Administrator
- Agent Developer
- Operator
- Reviewer
- Viewer

Implement role-based permissions.

Enforce authorization on backend endpoints.

Prevent:

- Cross-workspace data access
- Unauthorized agent execution
- Unauthorized tool usage
- Unauthorized approval actions
- Unauthorized artifact access
- Unauthorized secret access

Local unauthenticated mode must bind to loopback by default.

Do not expose unauthenticated local mode publicly.

## 48. Observability and tracing

Implement execution observability.

Track:

- Execution traces
- Agent invocation spans
- Model request spans
- Tool execution spans
- Task execution duration
- Queue wait duration
- Retry events
- Errors
- Token usage
- Estimated cost

Use OpenTelemetry where appropriate.

Provide:

- Trace visualization
- Parent-child span relationships
- Execution waterfall
- Error inspection
- Performance breakdown
- Exportable trace data

Redact secrets and sensitive payloads.

Do not store private model chain-of-thought.

Allow users to configure logging and retention policies.

## 49. API playground

Create an integrated developer API playground.

Features:

- Endpoint selection
- HTTP method selection
- JSON request editor
- Request header configuration
- API key configuration
- Execute request
- Response status
- Response time
- Formatted JSON response
- Copy request
- Copy response
- Generated cURL
- Generated Python
- Generated JavaScript

Restrict requests to configured SwarmX endpoints.

Do not expose unrestricted server-side request functionality.

## 50. Python SDK and CLI

Create an optional Python SDK.

Example:

```python
from swarmx import SwarmXClient

client = SwarmXClient(
    base_url="http://localhost:8000",
    api_key="YOUR_API_KEY"
)

agent = client.agents.create(
    name="Research Specialist",
    role="Researcher",
    objective="Collect and verify relevant information"
)

team = client.teams.create(
    name="Research Team",
    agent_ids=[agent.id],
    strategy="sequential"
)

execution = client.executions.start(
    team_id=team.id,
    objective="Prepare a technical research report"
)

result = client.executions.wait(execution.id)

print(result)
```

Implement supported SDK operations:

- Agent management
- Team management
- Workflow management
- Execution management
- Approval management
- Artifact retrieval
- Usage inspection

Create a CLI with commands such as:

```bash
swarmx agents list
swarmx agents create agent.json
swarmx teams list
swarmx workflows validate workflow.json
swarmx run --team TEAM_ID --objective "Analyze this dataset"
swarmx executions status EXECUTION_ID
swarmx executions logs EXECUTION_ID
swarmx executions cancel EXECUTION_ID
swarmx approvals list
swarmx artifacts download ARTIFACT_ID
swarmx mcp list
swarmx usage
```

Only document commands that are actually implemented.

## 51. Security and privacy

Implement:

- Secure authentication
- Password hashing
- Secret encryption
- API key management
- Role-based access control
- Workspace isolation
- Input validation
- Output validation
- Safe file uploads
- Path traversal prevention
- SQL injection prevention
- SSRF protection
- Configurable CORS
- Rate limiting
- Execution timeouts
- Resource limits
- Audit logging
- Secure artifact storage
- Data retention policies

Prevent:

- Unauthorized tool execution
- Privilege escalation
- Secret leakage
- Uncontrolled autonomous execution
- Infinite agent loops
- Unbounded task generation
- Unrestricted network access
- Unauthorized external modifications
- Unsafe code execution
- Cross-workspace information leakage

Do not expose API keys to agents unless a tool specifically requires access through a controlled backend mechanism.

Never allow agents to modify security enforcement code.

## 52. Responsible autonomous AI

SwarmX must operate within user-defined objectives and explicit permissions.

Implement safeguards against:

- Unauthorized goal expansion
- Autonomous permission escalation
- Self-replication
- Unbounded agent creation
- Uncontrolled resource acquisition
- Concealment of external actions
- Circumvention of approval requirements
- Unbounded execution persistence

Provide:

- Emergency stop
- Global execution limits
- Per-execution cancellation
- Clear approval checkpoints
- Transparent tool activity
- Human supervision
- Configurable autonomy levels

Autonomy levels:

1. Advisory: agents propose actions only.
2. Assisted: agents execute approved low-risk operations.
3. Bounded autonomous: agents execute explicitly authorized operations within strict budgets and policies.

No autonomy level may override backend security enforcement.

Do not allow agents to redefine their own objectives or permissions.

## 53. Repository structure

Create a monorepo similar to:

```text
SwarmX/
├── frontend/
│   ├── app/
│   ├── components/
│   │   ├── dashboard/
│   │   ├── agents/
│   │   ├── teams/
│   │   ├── workflows/
│   │   ├── command-center/
│   │   ├── graph/
│   │   ├── executions/
│   │   ├── messages/
│   │   ├── approvals/
│   │   ├── evaluations/
│   │   └── ui/
│   ├── hooks/
│   ├── stores/
│   ├── lib/
│   ├── types/
│   ├── public/
│   └── package.json
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── database/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── workers/
│   │   └── main.py
│   ├── migrations/
│   ├── tests/
│   └── requirements/
├── swarm-engine/
│   ├── agents/
│   ├── teams/
│   ├── orchestration/
│   ├── planning/
│   ├── delegation/
│   ├── communication/
│   ├── blackboard/
│   ├── memory/
│   ├── context/
│   ├── workflows/
│   ├── runtimes/
│   │   ├── langgraph/
│   │   └── crewai/
│   ├── providers/
│   ├── tools/
│   ├── mcp/
│   ├── policies/
│   ├── approvals/
│   ├── checkpoints/
│   ├── evaluation/
│   ├── observability/
│   └── tests/
├── integrations/
├── agent-templates/
├── team-templates/
├── workflow-templates/
├── evaluation-datasets/
├── sdk/
│   └── python/
├── cli/
├── scripts/
├── docs/
├── deployment/
├── .github/
│   └── workflows/
├── docker-compose.yml
├── .env.example
├── .gitignore
├── Makefile
├── README.md
├── CONTRIBUTING.md
├── SECURITY.md
├── CHANGELOG.md
└── LICENSE
```

Use valid installable Python package names.

Adjust the structure when technically necessary.

Do not commit API keys, private documents, generated execution artifacts or sensitive logs.

## 54. Testing requirements

Implement comprehensive automated tests.

### Agent tests

- Agent creation
- Agent configuration validation
- Model provider selection
- Structured output validation
- Tool assignment
- Permission enforcement

### Orchestration tests

- Sequential execution
- Parallel execution
- Hierarchical execution
- Conditional routing
- Task dependencies
- Delegation limits
- Retry behavior
- Execution cancellation
- Checkpoint recovery

### Communication tests

- Direct messages
- Broadcast messages
- Message authorization
- Shared blackboard updates
- Message size limits

### Memory tests

- Memory creation
- Memory retrieval
- Memory isolation
- Memory deletion
- Retention enforcement

### MCP tests

- Server connection
- Capability discovery
- Tool discovery
- Tool invocation
- Connection failures
- Unauthorized tool rejection

### Security tests

- Unauthorized tool calls
- Prompt injection through tool output
- Secret redaction
- Workspace isolation
- Approval bypass attempts
- Modified approved parameters
- Unbounded task generation
- Recursive delegation
- Unauthorized filesystem access
- SSRF prevention

### Evaluation tests

- Deterministic scoring
- Output schema validation
- Reference-answer evaluation
- Metric aggregation

### Frontend tests

- Agent builder
- Team builder
- Workflow editor
- Command center
- Execution timeline
- Approval controls
- Artifact downloads
- Error handling

### End-to-end tests

Verify:

```text
Create Agent
→ Configure Provider
→ Create Team
→ Define Objective
→ Generate Plan
→ Validate Plan
→ Execute Agents
→ Exchange Messages
→ Request Tool
→ Enforce Policy
→ Request Approval if Required
→ Complete Tasks
→ Generate Artifact
→ Review Execution
→ Export Results
```

Use deterministic fake providers only inside explicitly labeled automated tests.

Do not expose fake providers as real AI execution in the final application.

Provide optional live-provider integration tests requiring user-configured credentials.

Do not claim live model execution is verified if credentials are unavailable.

## 55. Performance and resource optimization

Implement:

- Async model requests
- Bounded concurrency
- Connection pooling
- Provider rate limiting
- Retry backoff
- Efficient context assembly
- Lazy loading
- Pagination
- Event batching
- Background execution
- Durable checkpoints
- Memory pruning
- Artifact cleanup
- Execution cancellation
- Token budget enforcement

Avoid uncontrolled parallel model calls.

Avoid duplicate model requests.

Cache only where appropriate and permitted.

Measure actual:

- Execution duration
- Agent invocation latency
- Tool latency
- Queue wait time
- Model request count
- Token usage
- Estimated cost
- Task completion rate

Do not fabricate performance benchmarks.

## 56. Deployment modes

### Mode A — Lightweight local development

Run:

- Next.js frontend
- FastAPI backend
- SQLite
- Local execution worker
- LangGraph
- Configured external LLM provider

This mode must work without Redis, PostgreSQL or GPU hardware.

### Mode B — Full self-hosted platform

Run:

- Next.js
- FastAPI
- PostgreSQL
- Redis
- Celery workers
- Workflow scheduler
- LangGraph
- Optional CrewAI adapter
- MCP integrations
- Persistent artifact storage

Use Docker Compose.

### Mode C — Public web deployment

Deploy the frontend to Vercel or another compatible frontend platform.

Deploy the backend, persistent workers and scheduler to compatible infrastructure.

Use configurable backend URLs.

Do not assume Vercel can host persistent agent workers or long-running workflow executions.

### Mode D — Local model deployment

Support configured Ollama-compatible models where hardware permits.

Display model availability and tool calling compatibility.

Do not assume every local model supports structured outputs or reliable tool calling.

### Public demonstration mode

Provide:

- Restricted agent counts
- Restricted execution budgets
- Restricted tool access
- Small demonstration workflows
- Read-only integrations
- Limited concurrent executions

Require authentication and appropriate abuse prevention for publicly funded model usage.

Do not expose unrestricted provider credentials.

## 57. DevOps and CI/CD

Create:

- Frontend Dockerfile
- Backend Dockerfile
- Worker Dockerfile
- Docker Compose configuration
- Environment variable templates
- Database migrations
- Dependency lockfiles
- Development startup scripts
- Production startup scripts
- System verification scripts
- GitHub Actions workflows

Provide commands:

```bash
make setup
make dev
make test
make build
make seed
make migrate
make verify-system
make docker-up
make docker-down
make clean
```

Provide equivalent manual commands.

CI should verify:

- Python formatting
- Python linting
- Python tests
- TypeScript checks
- Frontend tests
- Frontend build
- Backend startup
- Workflow validation
- Deterministic orchestration tests
- Security policy tests
- Approval enforcement tests

Do not include live API credentials in CI.

## 58. Documentation

Create a professional GitHub README.

Include:

- SwarmX branding
- Project introduction
- Problem statement
- Core capabilities
- Multi-agent architecture
- Agent collaboration strategies
- Technology stack
- Actual application screenshots
- Installation instructions
- Hardware requirements
- Provider configuration
- Agent creation tutorial
- Team creation tutorial
- Workflow builder tutorial
- MCP integration tutorial
- Human approval tutorial
- Security architecture
- Evaluation methodology
- API examples
- SDK examples
- CLI examples
- Deployment instructions
- Troubleshooting
- Known limitations
- Contribution guidelines
- Roadmap
- License

Create additional documentation:

```text
docs/
├── architecture.md
├── installation.md
├── hardware-requirements.md
├── agent-builder.md
├── team-builder.md
├── collaboration-strategies.md
├── planning-engine.md
├── task-delegation.md
├── agent-communication.md
├── shared-blackboard.md
├── memory-system.md
├── context-management.md
├── model-providers.md
├── tool-registry.md
├── mcp-integration.md
├── workflow-builder.md
├── langgraph-runtime.md
├── crewai-adapter.md
├── execution-checkpoints.md
├── human-approval.md
├── security-policies.md
├── prompt-injection.md
├── sandboxing.md
├── cost-management.md
├── evaluation.md
├── benchmarking.md
├── observability.md
├── scheduling.md
├── api-reference.md
├── websocket-protocol.md
├── python-sdk.md
├── cli.md
├── privacy.md
├── deployment.md
└── troubleshooting.md
```

Reference official documentation and genuine technical sources.

Do not fabricate citations, screenshots or performance claims.

Use MIT as the default license for original project code.

Document third-party dependency licenses separately.

Project author: Amjad Azward.

## 59. Branding

Project name: SwarmX

Tagline: Individual intelligence. Collective power.

Category: Agentic AI, Multi-Agent Systems, AI Orchestration and Autonomous Intelligence

Business model: Free and open source

Create:

- Original SVG logo
- Favicon
- Application icon
- Open Graph metadata
- Social sharing preview
- Consistent application branding

Logo inspiration:

- Connected intelligent nodes
- Swarm behavior
- Distributed networks
- Geometric hexagonal structures
- Collaborative intelligence

Use a professional violet, cyan and dark navy visual identity.

Avoid copying existing AI company logos.

## 60. Implementation phases

### Phase 1 — Foundation

- Inspect development environment
- Verify dependencies
- Initialize repository
- Configure frontend
- Configure backend
- Configure database
- Implement workspace management

### Phase 2 — Agent intelligence

- Implement agent definitions
- Implement provider adapters
- Implement agent builder
- Implement structured outputs
- Implement agent playground
- Verify genuine model invocation

### Phase 3 — Multi-agent orchestration

- Implement team management
- Implement LangGraph runtime
- Implement sequential execution
- Implement parallel execution
- Implement hierarchical execution
- Implement task delegation
- Implement execution limits

### Phase 4 — Communication and memory

- Implement structured messages
- Implement shared blackboard
- Implement working memory
- Implement long-term memory
- Implement context management
- Implement knowledge integration

### Phase 5 — Tools and MCP

- Implement tool registry
- Implement safe built-in tools
- Implement MCP connections
- Implement tool discovery
- Implement tool permissions
- Implement tool execution logging

### Phase 6 — Visual orchestration

- Implement workflow builder
- Implement graph validation
- Implement command center
- Implement live execution events
- Implement timeline
- Implement replay

### Phase 7 — Governance and security

- Implement policy engine
- Implement human approvals
- Implement execution limits
- Implement token budgets
- Implement secret management
- Implement security tests
- Implement audit logs

### Phase 8 — Evaluation and developer tools

- Implement agent evaluation
- Implement team benchmarking
- Implement prompt versioning
- Implement artifact management
- Implement API playground
- Implement SDK
- Implement CLI

### Phase 9 — Advanced capabilities

- Implement optional CrewAI adapter
- Implement scheduled workflows
- Implement selected external integrations
- Implement observability
- Implement optional secure sandbox

### Phase 10 — Integration and deployment

- Connect frontend features to real backend services
- Run automated tests
- Resolve implementation errors
- Optimize resource usage
- Configure Docker
- Configure CI/CD
- Complete documentation
- Capture actual application screenshots
- Prepare deployment

Continue autonomously through the phases.

Maintain a working application after every phase.

Create an IMPLEMENTATION_STATUS.md document.

Track each feature as:

- Not started
- In progress
- Implemented
- Tested
- Blocked
- Unavailable

If a dependency, API credential or external integration is unavailable, document the blocker.

Do not replace missing functionality with fake agent activity.

## 61. Code quality requirements

- Use modular architecture.
- Use meaningful names.
- Use Python type annotations.
- Use TypeScript strict mode.
- Use typed execution state.
- Use reusable components.
- Avoid unnecessary dependencies.
- Avoid duplicated logic.
- Avoid excessive comments.
- Validate all external inputs.
- Validate structured model outputs.
- Handle errors correctly.
- Enforce execution limits.
- Preserve workspace isolation.
- Protect API credentials.
- Avoid hardcoded secrets.
- Avoid fabricated agent messages.
- Avoid fake tool calls.
- Avoid fake execution logs.
- Avoid fabricated benchmark results.
- Avoid nonfunctional buttons.
- Avoid mock APIs in the final application.
- Avoid placeholder core functionality.
- Do not overwrite unrelated existing files.

## 62. Final acceptance criteria

The project is complete when:

- The frontend builds successfully.
- The backend starts successfully.
- Agents can be created and configured.
- At least one configured model provider supports genuine invocation.
- Agent teams can be created.
- Sequential collaboration works.
- Parallel collaboration works.
- Hierarchical collaboration works.
- Objectives can be decomposed into structured tasks.
- Task dependencies are validated.
- Agent delegation respects configured limits.
- Agents exchange real structured messages.
- Shared blackboard entries persist.
- Agent memory respects access boundaries.
- Tools execute actual supported operations.
- MCP servers can be connected and inspected.
- Supported MCP tools can be invoked.
- The visual workflow editor executes real workflows.
- Live execution events reach the frontend.
- Execution timelines contain actual events.
- Human approval checkpoints pause execution.
- Unauthorized actions are rejected.
- Execution budgets are enforced.
- Agent loops are bounded.
- Execution cancellation works.
- Generated artifacts can be downloaded.
- Token usage is recorded where available.
- Evaluation results originate from actual executions.
- Security policies cannot be bypassed by agent instructions.
- Core automated tests pass.
- Lightweight local mode works.
- Documentation is complete.
- Deployment instructions are accurate.
- No core functionality relies on fabricated results.

Report optional and advanced modules individually as implemented, tested, untested or unavailable.

## 63. Final delivery report

After implementation, provide:

1. Completed project summary.
2. Final repository structure.
3. Implemented platform features.
4. Supported agent runtimes.
5. Supported collaboration strategies.
6. Supported model providers.
7. Verified model provider integrations.
8. Supported tools.
9. MCP integration verification.
10. Workflow execution verification.
11. Agent communication verification.
12. Memory system verification.
13. Human approval verification.
14. Security policy verification.
15. Actual execution examples.
16. Actual token usage and estimated cost results where available.
17. Evaluation results.
18. Benchmark results.
19. Frontend and backend build results.
20. Automated test results.
21. Hardware compatibility status.
22. Local startup commands.
23. Docker deployment instructions.
24. Public hosting instructions.
25. Known limitations.
26. Unfinished or unverified functionality.

Clearly distinguish implemented, tested, untested and unavailable functionality.

Do not claim unrestricted autonomy, guaranteed task correctness, perfect security or enterprise readiness without appropriate independent verification.

Start building SwarmX now.

Create the complete working repository, implement genuine multi-agent orchestration, execute available tests, resolve implementation errors and deliver a functional autonomous multi-agent intelligence platform rather than returning only an implementation plan.