import logging
from fastmcp import FastMCP
from skillport.modules.skills import list_skills, load_skill
from skillport.shared.config import Config

logger = logging.getLogger(__name__)

def register_prompts(mcp: FastMCP, config: Config) -> None:
    """Register individual prompts dynamically for each installed skill.

    Args:
        mcp: FastMCP server instance.
        config: Application configuration.
    """
    try:
        skills_result = list_skills(config=config)
        
        for s in skills_result.skills:
            # Replace characters that are invalid in prompt names
            # FastMCP prompt names usually match [a-zA-Z0-9_-]+
            safe_name = f"use_skill_{s.id.replace('-', '_').replace('/', '_')}"
            
            def _create_prompt(skill_id=s.id, p_name=safe_name, p_desc=s.description):
                @mcp.prompt(name=p_name, description=p_desc or f"Skill: {skill_id}")
                def handler() -> str:
                    try:
                        skill = load_skill(skill_id, config=config)
                        return f"以下のスキル指示に従って処理を行ってください：\n\n{skill.instructions}"
                    except Exception as e:
                        logger.error(f"Failed to load skill {skill_id} in prompt: {e}")
                        return f"エラー: スキル '{skill_id}' のロードに失敗しました。"
            
            _create_prompt()
            # print dynamically created prompt for debug (goes to stderr via logger)
            logger.info(f"Registered dynamic prompt: {safe_name} for skill {s.id}")
            
    except Exception as e:
        logger.error(f"Failed to register dynamic prompts: {e}")
