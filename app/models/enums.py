"""Enums for codebase classification."""

from enum import Enum


class CodebaseType(str, Enum):
    """Type of codebase being analyzed."""
    FRONTEND = "frontend"
    BACKEND = "backend"
    FULLSTACK = "fullstack"
    MOBILE = "mobile"
    ML = "machine_learning"
    DEVOPS = "devops"
    CLI = "cli"
    LIBRARY = "library"
    MONOREPO = "monorepo"
    UNKNOWN = "unknown"


class ArchitecturePattern(str, Enum):
    """Architecture pattern detected in the codebase."""
    MVC = "mvc"
    MVVM = "mvvm"
    CLEAN = "clean_architecture"
    HEXAGONAL = "hexagonal"
    MICROSERVICES = "microservices"
    SERVERLESS = "serverless"
    MONOLITH = "monolith"
    MODULAR = "modular"
    LAYERED = "layered"
    EVENT_DRIVEN = "event_driven"
    UNKNOWN = "unknown"
