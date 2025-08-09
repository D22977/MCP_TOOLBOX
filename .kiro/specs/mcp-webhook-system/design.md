# MCP Webhook System Design

## Overview

The MCP Webhook System serves as the entry point for the agent workflow pipeline, implementing a lightweight HTTP server that receives external events and converts them into MCP whiteboard tasks. The system bridges external triggers with the existing agent infrastructure, enabling automated responses to GitHub events, file system changes, and manual user commands.

## Architecture

### System Components

```mermaid
graph TB
    A[HTTP Webhook Server] --> B[Event Validator]
    B --> C[Event Router]
    C --> D[MCP Whiteboard Client]
    D --> E[Existing Agent Pipeline]
    
    F[Config Manager] --> A
    F --> C
    
    G[Auth Handler] --> B
    H[Logger] --> A
    H --> B
    H --> C
    H --> D
```

### Component Responsibilities

- **HTTP Webhook Server**: Receives and handles incoming HTTP requests
- **Event Validator**: Validates request format, authentication, and payload structure
- **Event Router**: Routes events to appropriate handlers based on event type
- **MCP Whiteboard Client**: Interfaces with existing MCP whiteboard system
- **Config Manager**: Manages webhook endpoints and routing configuration
- **Auth Handler**: Handles authentication and security validation
- **Logger**: Provides comprehensive logging and monitoring

## Components and Interfaces

### HTTP Webhook Server

**Technology**: FastAPI (Python) for lightweight, async HTTP handling

**Endpoints**:
- `POST /webhook/github` - GitHub webhook events
- `POST /webhook/filesystem` - File system change events  
- `POST /webhook/manual` - Manual user commands
- `GET /health` - Health check endpoint

**Interface**:
```python
class WebhookServer:
    async def receive_github_webhook(self, request: GitHubWebhookRequest) -> WebhookResponse
    async def receive_filesystem_webhook(self, request: FileSystemWebhookRequest) -> WebhookResponse
    async def receive_manual_command(self, request: ManualCommandRequest) -> WebhookResponse
    async def health_check(self) -> HealthResponse
```

### Event Validator

**Purpose**: Validate incoming webhook requests for format, authentication, and payload structure

**Interface**:
```python
class EventValidator:
    def validate_github_signature(self, payload: bytes, signature: str) -> bool
    def validate_api_key(self, api_key: str) -> bool
    def validate_payload_structure(self, payload: dict, event_type: str) -> ValidationResult
    def check_rate_limit(self, source_ip: str) -> bool
```

### Event Router

**Purpose**: Route validated events to appropriate processing handlers

**Interface**:
```python
class EventRouter:
    def route_event(self, event: WebhookEvent) -> RoutingDecision
    def get_handler_for_event_type(self, event_type: str) -> EventHandler
    def apply_routing_rules(self, event: WebhookEvent) -> List[Action]
```

### MCP Whiteboard Client

**Purpose**: Interface with existing MCP whiteboard system to create tasks

**Interface**:
```python
class MCPWhiteboardClient:
    async def create_whiteboard_task(self, event_data: dict) -> str
    async def update_task_status(self, task_id: str, status: str) -> bool
    async def get_task_result(self, task_id: str) -> TaskResult
```

## Data Models

### Webhook Event Structure

```python
@dataclass
class WebhookEvent:
    event_id: str
    event_type: str  # 'github', 'filesystem', 'manual'
    source: str
    timestamp: datetime
    payload: dict
    metadata: dict
```

### GitHub Webhook Event

```python
@dataclass
class GitHubWebhookEvent(WebhookEvent):
    repository: str
    action: str  # 'push', 'pull_request', 'issues', etc.
    branch: Optional[str]
    commit_sha: Optional[str]
    author: str
```

### File System Event

```python
@dataclass
class FileSystemEvent(WebhookEvent):
    file_path: str
    change_type: str  # 'created', 'modified', 'deleted'
    file_size: int
    checksum: str
```

### Manual Command Event

```python
@dataclass
class ManualCommandEvent(WebhookEvent):
    command: str
    parameters: dict
    user_id: str
    priority: int
```

## Error Handling

### Error Response Structure

```python
@dataclass
class ErrorResponse:
    error_code: str
    message: str
    details: Optional[dict]
    timestamp: datetime
    request_id: str
```

### Error Handling Strategy

1. **Validation Errors**: Return 400 Bad Request with detailed error information
2. **Authentication Errors**: Return 401 Unauthorized with minimal information
3. **Rate Limiting**: Return 429 Too Many Requests with retry-after header
4. **Internal Errors**: Return 500 Internal Server Error with request ID for tracking
5. **Downstream Failures**: Implement retry logic with exponential backoff

## Testing Strategy

### Unit Tests

- **Event Validation**: Test signature validation, payload structure validation
- **Event Routing**: Test routing logic for different event types
- **MCP Integration**: Test whiteboard task creation and status updates
- **Error Handling**: Test all error scenarios and response formats

### Integration Tests

- **End-to-End Webhook Flow**: Test complete webhook to agent pipeline
- **GitHub Integration**: Test with actual GitHub webhook payloads
- **Authentication**: Test various authentication scenarios
- **Rate Limiting**: Test rate limiting behavior under load

### Load Tests

- **Concurrent Webhooks**: Test handling multiple simultaneous webhook requests
- **High Frequency Events**: Test system behavior under high event frequency
- **Memory Usage**: Monitor memory usage under sustained load
- **Response Times**: Ensure response times remain acceptable under load

## Security Considerations

### Authentication Methods

1. **GitHub Webhooks**: HMAC-SHA256 signature validation using shared secret
2. **API Key Authentication**: Bearer token validation for manual commands
3. **IP Whitelisting**: Optional IP-based access control
4. **Rate Limiting**: Per-IP rate limiting to prevent abuse

### Security Headers

- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `X-XSS-Protection: 1; mode=block`
- `Strict-Transport-Security: max-age=31536000`

### Input Validation

- Strict payload size limits (max 1MB)
- JSON schema validation for all payloads
- Sanitization of user-provided strings
- Validation of all URL parameters

## Configuration

### Environment Variables

```bash
# Server Configuration
WEBHOOK_HOST=0.0.0.0
WEBHOOK_PORT=8080
WEBHOOK_WORKERS=4

# Security
GITHUB_WEBHOOK_SECRET=your_github_secret
API_KEY_SECRET=your_api_key
RATE_LIMIT_PER_MINUTE=60

# MCP Integration
MCP_WHITEBOARD_URL=http://localhost:3000
MCP_DATABASE_PATH=./mcp_system.db

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json
```

### Configuration File Structure

```yaml
webhooks:
  endpoints:
    - path: "/webhook/github"
      auth_type: "github_signature"
      rate_limit: 100
    - path: "/webhook/manual"
      auth_type: "api_key"
      rate_limit: 30

routing:
  rules:
    - event_type: "github.push"
      handler: "code_analysis"
      priority: 5
    - event_type: "github.pull_request"
      handler: "code_review"
      priority: 8

logging:
  level: "INFO"
  format: "json"
  file: "/var/log/webhook.log"
```

## Deployment

### Docker Configuration

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8080

CMD ["uvicorn", "webhook_server:app", "--host", "0.0.0.0", "--port", "8080"]
```

### Health Monitoring

- **Health Check Endpoint**: `/health` returns system status
- **Metrics Endpoint**: `/metrics` returns Prometheus-compatible metrics
- **Readiness Check**: Validates MCP whiteboard connectivity
- **Liveness Check**: Validates server responsiveness

## Integration Points

### Existing MCP Whiteboard

The webhook system integrates with the existing MCP whiteboard by:
1. Creating new whiteboard entries for each webhook event
2. Including all relevant event metadata in the whiteboard task
3. Triggering the existing Agent Router component
4. Using the existing database system for persistence

### Agent Pipeline Compatibility

The system maintains compatibility with the existing agent pipeline:
- Uses same task format as manual whiteboard entries
- Preserves existing agent routing logic
- Maintains existing logging and monitoring patterns
- Supports existing authentication and authorization