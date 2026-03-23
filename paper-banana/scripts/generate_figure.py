#!/usr/bin/env python3
"""
Generate academic illustrations from paper content using PaperBanana.

Usage:
    python generate_figure.py \
        --paper "path/to/paper.md" \
        --caption "Figure 1: Description of the desired figure..." \
        --output "path/to/output_dir" \
        [--mode demo_planner_critic] \
        [--critic-rounds 2] \
        [--aspect-ratio 16:9] \
        [--max-content-chars 25000] \
        [--sections "Abstract,Methods,Results"]

Requires:
    - PaperBanana installed at PAPER_BANANA_DIR (default: ~/vibes/bodydrugs/PaperBanana)
    - GEMINI_API_KEY or GOOGLE_API_KEY environment variable
"""

import argparse
import asyncio
import base64
import json
import os
import sys
import time
from pathlib import Path


def find_paper_banana_dir():
    """Locate the PaperBanana installation."""
    candidates = [
        os.environ.get("PAPER_BANANA_DIR", ""),
        str(Path.home() / "vibes" / "bodydrugs" / "PaperBanana"),
        str(Path.home() / "PaperBanana"),
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_dir() and ((Path(candidate) / "paperviz_processor.py").exists() or (Path(candidate) / "utils" / "paperviz_processor.py").exists()):
            return candidate
    return None


def setup_api_keys():
    """Map GEMINI_API_KEY to GOOGLE_API_KEY if needed."""
    if not os.environ.get("GOOGLE_API_KEY") and os.environ.get("GEMINI_API_KEY"):
        os.environ["GOOGLE_API_KEY"] = os.environ["GEMINI_API_KEY"]

    if not os.environ.get("GOOGLE_API_KEY"):
        print("Error: No API key found.", file=sys.stderr)
        print("Set GEMINI_API_KEY or GOOGLE_API_KEY environment variable.", file=sys.stderr)
        sys.exit(1)


def read_paper(paper_path: str) -> str:
    """Read paper content from file."""
    path = Path(paper_path)
    if not path.exists():
        print(f"Error: Paper file not found: {paper_path}", file=sys.stderr)
        sys.exit(1)

    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def extract_sections(content: str, sections: list[str] | None, max_chars: int) -> str:
    """Extract and truncate paper content.

    If sections is None, returns the full content truncated to max_chars.
    If sections is provided, tries to extract those sections by header matching.
    """
    if sections is None:
        if len(content) > max_chars:
            print(f"Content truncated from {len(content)} to {max_chars} chars")
            return content[:max_chars]
        return content

    extracted = []
    lines = content.split("\n")
    current_section = None
    current_lines = []

    section_lower = [s.lower().strip() for s in sections]

    for line in lines:
        stripped = line.strip().lower()
        # Check if this line is a section header
        is_header = stripped.startswith("**") or stripped.startswith("#")
        if is_header:
            # Save previous section if it was one we wanted
            if current_section is not None:
                extracted.append("\n".join(current_lines))
                current_section = None
                current_lines = []

            # Check if this header matches any requested section
            for sec in section_lower:
                if sec in stripped:
                    current_section = sec
                    current_lines = [line]
                    break
        elif current_section is not None:
            current_lines.append(line)

    # Don't forget the last section
    if current_section is not None:
        extracted.append("\n".join(current_lines))

    result = "\n\n".join(extracted) if extracted else content
    if len(result) > max_chars:
        print(f"Content truncated from {len(result)} to {max_chars} chars")
        result = result[:max_chars]

    print(f"Extracted content: {len(result)} chars")
    return result


async def run_pipeline(
    paper_banana_dir: str,
    content: str,
    caption: str,
    output_dir: str,
    mode: str,
    critic_rounds: int,
    aspect_ratio: str,
    figure_name: str,
):
    """Run the PaperBanana pipeline."""
    # Add PaperBanana to sys.path
    sys.path.insert(0, paper_banana_dir)
    os.chdir(paper_banana_dir)

    from utils import config
    from utils.paperviz_processor import PaperVizProcessor
    from agents.planner_agent import PlannerAgent
    from agents.visualizer_agent import VisualizerAgent
    from agents.stylist_agent import StylistAgent
    from agents.critic_agent import CriticAgent
    from agents.retriever_agent import RetrieverAgent
    from agents.vanilla_agent import VanillaAgent
    from agents.polish_agent import PolishAgent

    # Set up experiment config
    exp_config = config.ExpConfig(
        dataset_name="PaperBananaBench",
        split_name="demo",
        exp_mode=mode,
        retrieval_setting="none",
        max_critic_rounds=critic_rounds,
        work_dir=Path(paper_banana_dir),
    )

    # Prepare input data
    input_data = {
        "filename": figure_name,
        "caption": caption,
        "content": content,
        "visual_intent": caption,
        "additional_info": {"rounded_ratio": aspect_ratio},
        "max_critic_rounds": critic_rounds,
    }

    # Initialize processor
    processor = PaperVizProcessor(
        exp_config=exp_config,
        vanilla_agent=VanillaAgent(exp_config=exp_config),
        planner_agent=PlannerAgent(exp_config=exp_config),
        visualizer_agent=VisualizerAgent(exp_config=exp_config),
        stylist_agent=StylistAgent(exp_config=exp_config),
        critic_agent=CriticAgent(exp_config=exp_config),
        retriever_agent=RetrieverAgent(exp_config=exp_config),
        polish_agent=PolishAgent(exp_config=exp_config),
    )

    print(f"Running pipeline: {mode}")
    print(f"Critic rounds: {critic_rounds}")
    print(f"Aspect ratio: {aspect_ratio}")
    start_time = time.time()

    results = []
    async for result_data in processor.process_queries_batch(
        [input_data], max_concurrent=1, do_eval=False
    ):
        results.append(result_data)

    elapsed = time.time() - start_time
    print(f"Pipeline completed in {elapsed:.1f}s")

    # Save results
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    if not results:
        print("Error: No results generated.", file=sys.stderr)
        sys.exit(1)

    result = results[0]

    # Find the best image (last critic round, or planner output)
    task = "diagram"
    image_key = None
    description_key = None

    # Try critic rounds in reverse order
    for round_num in range(critic_rounds + 1, -1, -1):
        candidate_key = f"target_{task}_critic_desc{round_num}_base64_jpg"
        if candidate_key in result and result[candidate_key]:
            image_key = candidate_key
            description_key = f"target_{task}_critic_desc{round_num}"
            print(f"Using critic round {round_num} output")
            break

    # Fallback to planner output
    if image_key is None:
        for key in [f"target_{task}_desc0_base64_jpg", f"target_{task}_stylist_desc0_base64_jpg"]:
            if key in result and result[key]:
                image_key = key
                description_key = key.replace("_base64_jpg", "")
                print("Using planner output (no critic rounds completed)")
                break

    if image_key is None:
        print("Error: No image found in results.", file=sys.stderr)
        sys.exit(1)

    # Save best image
    img_data = base64.b64decode(result[image_key])
    best_path = output_path / f"{figure_name}_final.jpg"
    with open(best_path, "wb") as f:
        f.write(img_data)
    print(f"Final image: {best_path.resolve()}")

    # Save all intermediate images
    for key, value in result.items():
        if key.endswith("_base64_jpg") and value:
            short_name = key.replace("target_diagram_", "").replace("_base64_jpg", "")
            img_path = output_path / f"{figure_name}_{short_name}.jpg"
            with open(img_path, "wb") as f:
                f.write(base64.b64decode(value))

    # Save description
    if description_key and description_key in result:
        desc_path = output_path / f"{figure_name}_description.txt"
        with open(desc_path, "w", encoding="utf-8") as f:
            f.write(result[description_key])
        print(f"Description: {desc_path.resolve()}")

    # Save full result (without base64 images for readability)
    result_clean = {k: v for k, v in result.items() if not k.endswith("_base64_jpg")}
    json_path = output_path / f"{figure_name}_result.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result_clean, f, indent=2, default=str)

    print(f"\nAll outputs saved to: {output_path.resolve()}")


def main():
    parser = argparse.ArgumentParser(
        description="Generate academic illustrations from paper content using PaperBanana"
    )
    parser.add_argument(
        "--paper", "-p", required=True,
        help="Path to paper file (markdown or text)"
    )
    parser.add_argument(
        "--caption", "-c", required=True,
        help="Figure caption / description of desired illustration"
    )
    parser.add_argument(
        "--output", "-o", default=".",
        help="Output directory (default: current directory)"
    )
    parser.add_argument(
        "--name", "-n", default="figure",
        help="Figure name prefix for output files (default: figure)"
    )
    parser.add_argument(
        "--mode", "-m", default="demo_planner_critic",
        choices=["demo_planner_critic", "demo_full", "vanilla"],
        help="Pipeline mode (default: demo_planner_critic)"
    )
    parser.add_argument(
        "--critic-rounds", "-r", type=int, default=2,
        help="Max critic refinement rounds (default: 2)"
    )
    parser.add_argument(
        "--aspect-ratio", "-a", default="16:9",
        choices=["16:9", "21:9", "3:2"],
        help="Output aspect ratio (default: 16:9)"
    )
    parser.add_argument(
        "--max-content-chars", type=int, default=25000,
        help="Max chars to extract from paper (default: 25000)"
    )
    parser.add_argument(
        "--sections", "-s", default=None,
        help="Comma-separated section names to extract (default: all content)"
    )

    args = parser.parse_args()

    # Find PaperBanana installation
    pb_dir = find_paper_banana_dir()
    if pb_dir is None:
        print("Error: PaperBanana installation not found.", file=sys.stderr)
        print("Set PAPER_BANANA_DIR environment variable or install to ~/vibes/bodydrugs/PaperBanana", file=sys.stderr)
        sys.exit(1)
    print(f"PaperBanana: {pb_dir}")

    # Setup
    setup_api_keys()

    # Read and extract paper content
    content = read_paper(args.paper)
    sections = args.sections.split(",") if args.sections else None
    extracted = extract_sections(content, sections, args.max_content_chars)

    # Run pipeline
    asyncio.run(run_pipeline(
        paper_banana_dir=pb_dir,
        content=extracted,
        caption=args.caption,
        output_dir=args.output,
        mode=args.mode,
        critic_rounds=args.critic_rounds,
        aspect_ratio=args.aspect_ratio,
        figure_name=args.name,
    ))


if __name__ == "__main__":
    main()
