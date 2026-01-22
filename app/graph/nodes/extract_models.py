"""Node 7: Extract database models."""

from typing import List
import re

from ...models.state import AgentState, DatabaseModel


def extract_data_models_node(state: AgentState) -> dict:
    """
    Phase 7: Extract database models from file analyses.
    
    Identifies:
    1. ORM models (SQLAlchemy, Prisma, Drizzle, TypeORM)
    2. Schema definitions
    3. Entity definitions
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state dict
    """
    reasoning_log = ["Extracting database models..."]
    
    file_analyses = state.get("file_analyses", [])
    detected_frameworks = state.get("detected_frameworks", [])
    
    models: List[DatabaseModel] = []
    
    for analysis in file_analyses:
        # Check if this is a model file
        is_model_file = (
            "model" in analysis.relative_path.lower() or
            "entity" in analysis.relative_path.lower() or
            "schema" in analysis.relative_path.lower() or
            analysis.layer == "data"
        )
        
        if not is_model_file and not analysis.classes:
            continue
        
        # Extract from classes
        for cls in analysis.classes:
            cls_name = cls.get("name", "")
            cls_desc = cls.get("description", "")
            
            # Check if it looks like a model
            is_model = (
                "model" in cls_desc.lower() or
                "entity" in cls_desc.lower() or
                "schema" in cls_desc.lower() or
                cls_name.endswith("Model") or
                cls_name.endswith("Entity") or
                cls_name.endswith("Schema")
            )
            
            if is_model or is_model_file:
                models.append(DatabaseModel(
                    name=cls_name,
                    file_path=analysis.relative_path,
                    fields=[],  # Would need deeper analysis
                    relationships=[],
                ))
        
        # Pattern-based extraction from content
        if analysis.chunks:
            content = analysis.chunks[0].content
            extracted = _extract_models_from_content(
                content,
                analysis.language,
                analysis.relative_path
            )
            
            for model in extracted:
                # Avoid duplicates
                if not any(m.name == model.name for m in models):
                    models.append(model)
    
    reasoning_log.append(f"Found {len(models)} database models")
    
    return {
        "database_models": models,
        "current_phase": "models_extracted",
        "reasoning_log": reasoning_log,
    }


def _extract_models_from_content(
    content: str,
    language: str,
    file_path: str,
) -> List[DatabaseModel]:
    """Extract database models from file content."""
    models = []
    
    if language == "python":
        # SQLAlchemy models
        sqlalchemy_pattern = r'class\s+(\w+)\s*\([^)]*(?:Base|Model|DeclarativeBase)[^)]*\)'
        matches = re.findall(sqlalchemy_pattern, content)
        for name in matches:
            fields = _extract_sqlalchemy_fields(content, name)
            models.append(DatabaseModel(
                name=name,
                file_path=file_path,
                fields=fields,
                relationships=[],
            ))
        
        # Django models
        django_pattern = r'class\s+(\w+)\s*\(\s*models\.Model\s*\)'
        matches = re.findall(django_pattern, content)
        for name in matches:
            models.append(DatabaseModel(
                name=name,
                file_path=file_path,
                fields=[],
                relationships=[],
            ))
        
        # Pydantic models (for schema definition)
        pydantic_pattern = r'class\s+(\w+)\s*\(\s*(?:BaseModel|SQLModel)\s*\)'
        matches = re.findall(pydantic_pattern, content)
        for name in matches:
            models.append(DatabaseModel(
                name=name,
                file_path=file_path,
                fields=[],
                relationships=[],
            ))
    
    elif language in ["typescript", "javascript"]:
        # Prisma models (from schema.prisma)
        if "prisma" in file_path.lower():
            prisma_pattern = r'model\s+(\w+)\s*\{'
            matches = re.findall(prisma_pattern, content)
            for name in matches:
                models.append(DatabaseModel(
                    name=name,
                    file_path=file_path,
                    fields=[],
                    relationships=[],
                ))
        
        # TypeORM entities
        typeorm_pattern = r'@Entity\s*\([^)]*\)\s*(?:export\s+)?class\s+(\w+)'
        matches = re.findall(typeorm_pattern, content)
        for name in matches:
            models.append(DatabaseModel(
                name=name,
                file_path=file_path,
                fields=[],
                relationships=[],
            ))
        
        # Drizzle schemas
        drizzle_pattern = r'export\s+const\s+(\w+)\s*=\s*(?:pgTable|mysqlTable|sqliteTable)'
        matches = re.findall(drizzle_pattern, content)
        for name in matches:
            models.append(DatabaseModel(
                name=name,
                file_path=file_path,
                fields=[],
                relationships=[],
            ))
    
    elif language == "go":
        # GORM models
        gorm_pattern = r'type\s+(\w+)\s+struct\s*\{[^}]*gorm\.Model'
        matches = re.findall(gorm_pattern, content, re.DOTALL)
        for name in matches:
            models.append(DatabaseModel(
                name=name,
                file_path=file_path,
                fields=[],
                relationships=[],
            ))
    
    return models


def _extract_sqlalchemy_fields(content: str, model_name: str) -> List[dict]:
    """Extract fields from a SQLAlchemy model."""
    fields = []
    
    # Find the class definition
    class_pattern = rf'class\s+{model_name}\s*\([^)]*\)\s*:\s*(.*?)(?=class\s|\Z)'
    match = re.search(class_pattern, content, re.DOTALL)
    
    if match:
        class_body = match.group(1)
        
        # Find Column definitions
        column_pattern = r'(\w+)\s*=\s*(?:Column|mapped_column)\s*\(\s*(\w+)'
        columns = re.findall(column_pattern, class_body)
        
        for name, col_type in columns:
            fields.append({
                "name": name,
                "type": col_type,
            })
    
    return fields
