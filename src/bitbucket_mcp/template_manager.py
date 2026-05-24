import os
import json
from typing import Dict, Any, List
import jsonschema
from jinja2 import Environment, BaseLoader

class TemplateManager:
    def __init__(self, templates_dir: str = None):
        if templates_dir is None:
            # Default to the templates directory alongside this file
            templates_dir = os.path.join(os.path.dirname(__file__), "templates")
        
        self.templates_dir = templates_dir
        self.templates: Dict[str, Dict[str, Any]] = {}
        self.jinja_env = Environment(loader=BaseLoader())
        self.load_templates()
        
        # Load JIRA_BASE_URL from environment for templates that need it
        self.jira_base_url = os.environ.get("JIRA_BASE_URL", "https://jira.example.com")

    def load_templates(self):
        """Load all .json template definition files from the templates directory."""
        if not os.path.exists(self.templates_dir):
            return

        for filename in os.listdir(self.templates_dir):
            if filename.endswith(".json"):
                filepath = os.path.join(self.templates_dir, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        template_def = json.load(f)
                        
                        name = template_def.get("name")
                        if name:
                            # Pre-compile the jinja template for faster rendering
                            template_def["_jinja_template"] = self.jinja_env.from_string(template_def.get("template", ""))
                            self.templates[name] = template_def
                except Exception as e:
                    print(f"Error loading template {filename}: {e}")

    def get_templates(self) -> List[Dict[str, Any]]:
        """Return a list of all loaded templates."""
        return list(self.templates.values())

    def get_template(self, name: str) -> Dict[str, Any]:
        """Get a specific template definition by name."""
        return self.templates.get(name)

    def render_template(self, name: str, data: Dict[str, Any]) -> str:
        """
        Validate data against the template schema and render the comment string.
        Raises ValueError if the template doesn't exist.
        Raises jsonschema.ValidationError if data doesn't match the schema.
        """
        template_def = self.get_template(name)
        if not template_def:
            raise ValueError(f"Template '{name}' not found.")

        schema = template_def.get("schema")
        if schema:
            jsonschema.validate(instance=data, schema=schema)

        jinja_template = template_def.get("_jinja_template")
        if not jinja_template:
            raise ValueError(f"Template '{name}' has no template string defined.")

        # Inject global variables
        render_context = {
            **data,
            "jira_base_url": self.jira_base_url
        }
        
        return jinja_template.render(**render_context)
