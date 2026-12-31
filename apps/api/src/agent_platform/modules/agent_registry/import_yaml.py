from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from agent_platform.infrastructure.database.session import SessionFactory, dispose_engine
from agent_platform.modules.agent_registry import models as _agent_registry_models  # noqa: F401
from agent_platform.modules.agent_registry.service import AgentRegistryService
from agent_platform.modules.agent_registry.yaml_importer import import_agent_definitions

# Import model modules so all tables are registered in the shared SQLAlchemy metadata.
from agent_platform.modules.identity import models as _identity_models  # noqa: F401


async def _run(directory: Path) -> int:
    try:
        async with SessionFactory() as session:
            service = AgentRegistryService(session)
            report = await import_agent_definitions(directory, service)

        print(f"Discovered: {report.discovered}")
        print(f"Created agents: {len(report.created_agents)}")
        for agent_id in report.created_agents:
            print(f"  + {agent_id}")
        print(f"Created versions: {len(report.created_versions)}")
        for identity in report.created_versions:
            print(f"  + {identity}")
        print(f"Unchanged: {len(report.unchanged)}")
        for identity in report.unchanged:
            print(f"  = {identity}")
        print(f"Issues: {len(report.issues)}")
        for issue in report.issues:
            print(f"  ! {issue.path}: {issue.message}")
        return 0 if report.succeeded else 1
    finally:
        await dispose_engine()


def main() -> None:
    parser = argparse.ArgumentParser(description="Import declarative agent YAML definitions")
    parser.add_argument(
        "--directory",
        type=Path,
        default=Path("agents"),
        help="root directory containing agent folders (default: ./agents)",
    )
    args = parser.parse_args()
    raise SystemExit(asyncio.run(_run(args.directory)))


if __name__ == "__main__":
    main()
