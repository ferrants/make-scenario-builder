# Make Scenario Builder

A Python library for building, managing, and deploying Make.com scenarios with a configuration-driven approach. This package provides the core tooling while allowing you to maintain your own private repository of scenarios and templates.

Recommend using with an AI IDE - Cursor, opencode, Claude Code, etc.

Recommended workflow with AI IDE:

1. Pull scenarios from a Make.com instance or download from Make templates. `make-scenario-builder pull config.yaml`
2. Use AI IDE to make a template from a scenario you pulled down. "Look at pulled_scenarios/my_emailing_scenario.json and turn it into a template, turning the target email address into a parameter. Then add that to my config.yaml"
3. Build your scenarios for your config: `make-scenario-builder build config.yaml`
4. Push to Make.com instance: `make-scenario-builder push config.yaml`

Make Scenario Builder was created to help manage Make.com scenarios similar to how n8n-workflow-builder manages n8n workflows.

## Features

- **Multi-resource support**: Manage scenarios, blueprints, AI agents, agents, and tools
- **Config-driven management** using YAML configuration files
- **Template system** for parameterized resources using Jinja2
- **Secure secrets management** with .env file integration
- **CLI interface** with build, pull, push, and compare commands
- **Resource comparison** to track differences between local and remote resources
- **Make.com API integration** for seamless resource deployment

## Installation

### Install from PyPI (Recommended)
```bash
# Install the latest stable version
pip install make-scenario-builder

# Install with development dependencies (for contributing)
pip install make-scenario-builder[dev]
```

### Install from Source
```bash
# Clone and install in development mode
git clone https://github.com/your-org/make-scenario-builder.git
cd make-scenario-builder
pip install -e .
```

## Setting Up Your Scenario Repository

After installing the library, you'll need to create your own repository to store scenarios, templates, and configuration. This repository should be private to your organization.

### 1. Create Your Scenario Repository

```bash
# Create a new repository for your scenarios
mkdir my-make-scenarios
cd my-make-scenarios
git init

# Create the recommended directory structure
mkdir -p templates scenarios built_scenarios pulled_scenarios
```

### 2. Set Up Configuration Files

Create your environment file:
```
# Create .env file with your Make.com credentials
MAKE_API_KEY=your_make_api_key_here
```

Create your configuration file:
```
make_instance:
  name: "Production Make"
  url: "https://eu1.make.com/api/v2"
  api_key_env: "MAKE_API_KEY"

output_dir: "built_scenarios"
pulled_dir: "pulled_scenarios"

scenarios:
  # Add your scenario definitions here
  # See examples below
```

### 3. Set Up Git Ignore

```
# Environment files
.env
.env.local

# Generated scenarios
built_scenarios/
pulled_scenarios/

# Python
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
*.so
.coverage
.pytest_cache/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
```

### 4. Quick Start

1. **Build scenarios**:
    ```bash
    make-scenario-builder build config.yaml
    ```

2. **Push to Make.com**:
    ```bash
    make-scenario-builder push config.yaml
    ```

### 5. Recommended Repository Structure

```
my-make-scenarios/
├── templates/                 # Jinja2 scenario templates
│   ├── data-sync.yaml        # Reusable templates
│   └── email-scraper.yaml    # Parameterized scenarios
├── scenarios/                # Static scenario files
│   └── legacy-scenario.json  # Direct scenario files
├── built_scenarios/          # Generated scenarios (gitignored)
├── pulled_scenarios/         # Downloaded scenarios (gitignored)
├── config.yaml              # Scenario definitions
├── .env                     # Environment variables (gitignored)
├── .gitignore              # Git ignore rules
└── README.md               # Your scenario documentation
```

## Supported Resources

Make Scenario Builder supports managing multiple types of Make.com resources:

### **Scenarios**
Automation workflows that connect apps and services together.

### **Blueprints**
Versioned templates and definitions of scenario structures.

### **AI Agents** (Beta)
AI-powered agents for automated tasks and interactions.

### **Agents**
Regular agents for system monitoring and automation.

### **Tools**
Configuration tools for extending scenario functionality.

## Configuration

### Environment Variables (.env)

```env
MAKE_API_KEY=your_make_api_key_here
MAKE_TEAM_ID=your_team_id_here
MAKE_ORGANIZATION_ID=your_organization_id_here
```

### Configuration File (config.yaml)

```yaml
make_instance:
  name: "Production Make"
  url: "https://eu1.make.com/api/v2"
  api_key_env: "MAKE_API_KEY"

output_dir: "built_resources"
pulled_dir: "pulled_resources"

# Scenarios (required)
scenarios:
  - name: "user-onboarding"
    file: "scenarios/user-onboarding.json"
    description: "Handles new user onboarding process"

  - name: "data-sync-customers"
    template: "templates/data-sync.yaml"
    description: "Syncs customer data between systems"
    parameters:
      source_system: "salesforce"
      target_system: "hubspot"
      sync_interval: "hourly"
      fields: ["name", "email", "company"]

# Blueprints (optional)
blueprints:
  - name: "user-onboarding-blueprint"
    file: "blueprints/blueprint.json"
    scenario_id: 12345
    description: "Blueprint for user onboarding"

# AI Agents (optional, beta)
ai_agents:
  - name: "customer-support-agent"
    file: "ai_agents/agent.json"
    team_id: 11111
    description: "AI agent for customer support"

# Agents (optional)
agents:
  - name: "monitoring-agent"
    file: "agents/agent.json"
    organization_id: 22222
    description: "System monitoring agent"

# Tools (optional)
tools:
  - name: "webhook-tool"
    file: "tools/tool.json"
    scenario_id: 12345
    description: "Webhook processing tool"
```

## CLI Commands

The CLI supports all resource types with consistent commands:

### Building Resources
```bash
# Build all resources
make-scenario-builder build config.yaml

# Build specific resource types
make-scenario-builder scenarios build config.yaml
make-scenario-builder blueprints build config.yaml
make-scenario-builder ai-agents build config.yaml
make-scenario-builder agents build config.yaml
make-scenario-builder tools build config.yaml
```

### Pulling Resources
```bash
# Pull all scenarios
make-scenario-builder scenarios pull config.yaml

# Pull blueprints for a specific scenario
make-scenario-builder blueprints pull config.yaml --scenario-id 12345

# Pull AI agents for a team
make-scenario-builder ai-agents pull config.yaml --team-id 11111

# Pull agents for an organization
make-scenario-builder agents pull config.yaml --organization-id 22222
```

### Comparing Resources
```bash
# Compare all scenarios
make-scenario-builder compare config.yaml

# Compare specific resource types
make-scenario-builder compare config.yaml --resource scenarios
make-scenario-builder compare config.yaml --resource blueprints
make-scenario-builder compare config.yaml --resource ai_agents
make-scenario-builder compare config.yaml --resource agents
make-scenario-builder compare config.yaml --resource tools
```

### Pushing Resources (Planned)
```bash
# Push scenarios to Make.com
make-scenario-builder scenarios push config.yaml

# Push with dry run
make-scenario-builder scenarios push config.yaml --dry-run
```

## Library Architecture

The make-scenario-builder library is structured as follows:

```
make_scenario_builder/        # Core library package
├── models/                  # Data models
│   └── config.py            # Configuration models
├── services/                # Business logic
│   ├── secrets.py           # Secrets management
│   ├── builder.py           # Scenario builder
│   ├── make_client.py       # Make.com API client
│   └── comparator.py        # Scenario comparison
├── utils/                   # Utilities
│   └── validation.py        # Validation helpers
└── cli.py                   # Command line interface
```

## Creating Templates

### Template System Overview

Templates use Jinja2 syntax and have access to:

- `scenario_name`: The name of the scenario being built
- `parameters`: Parameters defined in the configuration
- `secrets`: Non-sensitive configuration values

### Template Format Requirements

- **Templates must be JSON format** (despite `.yaml` extension)
- Templates are processed by Jinja2 before being parsed as JSON
- **Critical**: Make.com expressions like `{{ bundle.inputData }}` must be escaped

### Creating Templates from Existing Scenarios

1. **Pull an existing scenario**:
    ```bash
    make-scenario-builder pull config.yaml --scenario my-scenario
    ```

2. **Copy and parameterize**:
    ```bash
    cp pulled_scenarios/my-scenario.json templates/my-template.yaml
    ```

3. **Remove volatile fields** (id, createdAt, updatedAt, etc.)

4. **Parameterize values**:
    ```json
    {
      "name": "{{ scenario_name }}",
      "blueprint": {
        "nodes": [
          {
            "parameters": {
              "url": "https://api.example.com/{{ parameters.endpoint }}",
              "limit": {{ parameters.limit | default(10) }}
            }
          }
        ]
      }
    }
    ```

5. **Escape Make.com expressions**:
    ```json
    {
      "parameters": {
        "leftValue": "={{ '{{' }} bundle.inputData.website {{ '}}' }}",
        "jsCode": "const input = {{ '$' }}input.first().json.data"
      }
    }
    ```

### Template Testing Workflow

1. **Build and compare**:
    ```bash
    make-scenario-builder build config.yaml --scenario my-scenario
    make-scenario-builder compare config.yaml --scenario my-scenario
    ```

2. **Test deployment**:
    ```bash
    make-scenario-builder push config.yaml --scenario my-scenario --dry-run
    ```

### Example Template

Example template (`templates/data-sync.yaml`):
```json
{
  "name": "{{ scenario_name }}",
  "blueprint": {
    "nodes": [
      {
        "name": "Get {{ parameters.source_system | title }} Data",
        "type": "app:{{ parameters.source_system }}",
        "parameters": {
          "fields": {{ parameters.fields | tojson }},
          "url": "{{ parameters.api_url | urlencode }}"
        }
      }
    ]
  }
}
```

## Best Practices for Your Scenario Repository

### Version Control
- **Keep templates and config in git**: Track your scenario definitions and templates
- **Exclude sensitive data**: Never commit `.env` files or API keys
- **Exclude generated files**: Don't commit `built_scenarios/` or `pulled_scenarios/`

### Organization
- **Use descriptive names**: Name scenarios and templates clearly
- **Group related scenarios**: Use prefixes or directories for organization
- **Document parameters**: Add comments in config.yaml explaining parameters

### Security
- **Use environment variables**: Store API keys and secrets in `.env`
- **Separate environments**: Use different config files for dev/staging/prod
- **Credential management**: Reference credential IDs as parameters, not hardcoded

### Testing
- **Compare before deploying**: Always run compare to check differences
- **Use dry-run**: Test deployments with `--dry-run` flag
- **Single scenario testing**: Use `--scenario` flag during development

## Main Components

- **Scenarios**: Static JSON files or template-generated scenarios
- **Templates**: Jinja2 templates for parameterized scenarios
- **Builder**: Processes configuration and builds concrete Make.com scenarios
- **Make Client**: Handles API communication with Make.com instances
- **Comparator**: Compares built scenarios with deployed scenarios
- **Secrets Service**: Secure management of API keys and sensitive data

## API Reference

The package provides several key services:

- `SecretsService`: Manages environment variables and API keys
- `ScenarioBuilder`: Builds scenarios from configuration
- `MakeClient`: Communicates with Make.com REST API
- `ScenarioComparator`: Compares scenario versions
