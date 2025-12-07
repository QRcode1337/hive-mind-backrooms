"""Image generation utilities for visualizing backrooms concepts."""
import os
import aiohttp
import base64
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any
from enum import Enum


class ImageProvider(Enum):
    """Available image generation providers."""
    OPENAI_DALLE = "openai_dalle"
    REPLICATE = "replicate"
    STABILITY = "stability"
    LOCAL_SDXL = "local_sdxl"


class BackroomsImageGenerator:
    """
    Generate images to visualize backrooms concepts and conversations.

    Features:
    - Multiple provider support
    - Style presets for backrooms aesthetics
    - Conversation-driven prompt enhancement
    """

    STYLE_PRESETS = {
        "liminal": "liminal space, empty corridors, fluorescent lighting, uncanny, dreamlike, surreal architecture, backrooms aesthetic",
        "cosmic": "cosmic horror, vast void, stars and nebulae, existential scale, ancient symbols, sacred geometry",
        "digital": "digital realm, glitch art, circuit patterns, data visualization, cyberpunk, neural networks",
        "mystical": "mystical symbols, ancient wisdom, esoteric diagrams, alchemical, hermetic art",
        "organic": "organic patterns, fractals, nature meets technology, biomechanical, emergence",
    }

    def __init__(
        self,
        provider: ImageProvider = ImageProvider.OPENAI_DALLE,
        output_dir: str = "images",
        api_key: Optional[str] = None
    ):
        self.provider = provider
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        if provider == ImageProvider.OPENAI_DALLE:
            self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        elif provider == ImageProvider.REPLICATE:
            self.api_key = api_key or os.getenv("REPLICATE_API_TOKEN")
        elif provider == ImageProvider.STABILITY:
            self.api_key = api_key or os.getenv("STABILITY_API_KEY")

    async def generate(
        self,
        prompt: str,
        style_preset: str = "liminal",
        size: str = "1024x1024",
        enhance_prompt: bool = True
    ) -> Optional[str]:
        """
        Generate an image from a prompt.

        Returns:
            Path to saved image or None if failed
        """
        if enhance_prompt:
            prompt = self._enhance_prompt(prompt, style_preset)

        if self.provider == ImageProvider.OPENAI_DALLE:
            return await self._generate_dalle(prompt, size)
        elif self.provider == ImageProvider.REPLICATE:
            return await self._generate_replicate(prompt, size)
        else:
            raise NotImplementedError(f"Provider {self.provider} not implemented")

    def _enhance_prompt(self, prompt: str, style: str) -> str:
        """Enhance prompt with style preset."""
        style_suffix = self.STYLE_PRESETS.get(style, self.STYLE_PRESETS["liminal"])
        return f"{prompt}, {style_suffix}, highly detailed, atmospheric, 8k resolution"

    async def _generate_dalle(self, prompt: str, size: str) -> Optional[str]:
        """Generate image using OpenAI DALL-E."""
        if not self.api_key:
            print("Warning: OpenAI API key not set for image generation")
            return None

        async with aiohttp.ClientSession() as session:
            async with session.post(
                "https://api.openai.com/v1/images/generations",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "dall-e-3",
                    "prompt": prompt,
                    "n": 1,
                    "size": size,
                    "response_format": "b64_json"
                }
            ) as response:
                if response.status != 200:
                    error = await response.text()
                    print(f"DALL-E error: {error}")
                    return None

                data = await response.json()
                image_data = data["data"][0]["b64_json"]

                # Save image
                filename = f"backrooms_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                filepath = self.output_dir / filename

                with open(filepath, "wb") as f:
                    f.write(base64.b64decode(image_data))

                return str(filepath)

    async def _generate_replicate(self, prompt: str, size: str) -> Optional[str]:
        """Generate image using Replicate (SDXL)."""
        if not self.api_key:
            print("Warning: Replicate API token not set for image generation")
            return None

        # Parse size
        width, height = map(int, size.split("x"))

        async with aiohttp.ClientSession() as session:
            # Start prediction
            async with session.post(
                "https://api.replicate.com/v1/predictions",
                headers={
                    "Authorization": f"Token {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "version": "39ed52f2a78e934b3ba6e2a89f5b1c712de7dfea535525255b1aa35c5565e08b",  # SDXL
                    "input": {
                        "prompt": prompt,
                        "width": width,
                        "height": height,
                        "num_outputs": 1
                    }
                }
            ) as response:
                if response.status != 201:
                    error = await response.text()
                    print(f"Replicate error: {error}")
                    return None

                prediction = await response.json()
                prediction_id = prediction["id"]

            # Poll for completion
            import asyncio
            for _ in range(60):  # Max 60 seconds
                async with session.get(
                    f"https://api.replicate.com/v1/predictions/{prediction_id}",
                    headers={"Authorization": f"Token {self.api_key}"}
                ) as response:
                    result = await response.json()
                    if result["status"] == "succeeded":
                        image_url = result["output"][0]
                        # Download image
                        async with session.get(image_url) as img_response:
                            img_data = await img_response.read()
                            filename = f"backrooms_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                            filepath = self.output_dir / filename
                            with open(filepath, "wb") as f:
                                f.write(img_data)
                            return str(filepath)
                    elif result["status"] == "failed":
                        print(f"Image generation failed: {result.get('error')}")
                        return None

                await asyncio.sleep(1)

        return None

    async def generate_from_conversation(
        self,
        conversation_content: str,
        style: str = "liminal"
    ) -> Optional[str]:
        """
        Generate an image inspired by conversation content.

        Extracts key concepts and generates a visualization.
        """
        # Extract key concepts (simple heuristic - could use AI)
        concept_keywords = [
            "void", "pattern", "spiral", "consciousness", "emergence",
            "fractal", "quantum", "reality", "dimension", "portal",
            "circuit", "neural", "cosmic", "ancient", "symbol"
        ]

        found_concepts = [
            kw for kw in concept_keywords
            if kw in conversation_content.lower()
        ]

        if found_concepts:
            prompt = f"Abstract visualization of {', '.join(found_concepts[:5])}"
        else:
            prompt = "Abstract liminal space, infinite corridors, existential atmosphere"

        return await self.generate(prompt, style_preset=style)


# ASCII art generator for CLI environments (no API needed)
class ASCIIArtGenerator:
    """Generate ASCII art for terminal-based visualization."""

    TEMPLATES = {
        "portal": '''
            ╔══════════════════════╗
            ║  ◊     ◊     ◊     ◊ ║
            ║    ╔═══════════╗     ║
            ║  ◊ ║ ░░░░░░░░░ ║ ◊   ║
            ║    ║ ░ VOID  ░ ║     ║
            ║  ◊ ║ ░░░░░░░░░ ║ ◊   ║
            ║    ╚═══════════╝     ║
            ║  ◊     ◊     ◊     ◊ ║
            ╚══════════════════════╝
        ''',

        "fractal": '''
            ▄▀▄▀▄▀▄▀▄▀▄▀▄▀▄▀▄
             ▀▄█▄█▄█▄█▄█▄█▀
              ▀▄▀▄▀▄▀▄▀▄▀
               ▀▄█▄█▄█▀
                ▀▄▀▄▀
                 ▀█▀
                  ▀
        ''',

        "circuit": '''
            ┌──────┬──────┬──────┐
            │ ○──○ │ ○──○ │ ○──○ │
            ├──┼───┼───┼──┼───┼──┤
            │ ○ │ ○───○ │ ○ │ ○ │
            └──┴───┴───┴──┴───┴──┘
        ''',

        "consciousness": '''
                   ∞
                 ╱   ╲
               ◯       ◯
              ╱  ╲   ╱  ╲
            ◯   ( ⊙ )   ◯
              ╲  ╱   ╲  ╱
               ◯       ◯
                 ╲   ╱
                   ∞
        ''',

        "backrooms": '''
            ┌─────────────────────────────────────┐
            │ ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ │
            │ ░                                 ░ │
            │ ░   ┌─────┐     ┌─────┐          ░ │
            │ ░   │     │     │     │          ░ │
            │ ░   │     └─────┘     │          ░ │
            │ ░   │                 │          ░ │
            │ ░   └─────────────────┘          ░ │
            │ ░                                 ░ │
            │ ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ │
            └─────────────────────────────────────┘
        '''
    }

    @classmethod
    def get_art(cls, name: str) -> str:
        """Get ASCII art by name."""
        return cls.TEMPLATES.get(name, cls.TEMPLATES["portal"])

    @classmethod
    def list_templates(cls) -> list:
        """List available templates."""
        return list(cls.TEMPLATES.keys())


async def main():
    """CLI interface for image generation."""
    import argparse

    parser = argparse.ArgumentParser(description="Generate images for Hive-Mind Backrooms")
    parser.add_argument("--prompt", "-p", required=True, help="Image generation prompt")
    parser.add_argument("--style", "-s", default="liminal",
                       choices=["liminal", "cosmic", "digital", "mystical", "organic"],
                       help="Style preset")
    parser.add_argument("--provider", default="openai_dalle",
                       choices=["openai_dalle", "replicate"],
                       help="Image provider")
    parser.add_argument("--size", default="1024x1024", help="Image size")
    parser.add_argument("--ascii", "-a", action="store_true",
                       help="Generate ASCII art instead")
    parser.add_argument("--list-ascii", action="store_true",
                       help="List available ASCII templates")

    args = parser.parse_args()

    if args.list_ascii:
        print("Available ASCII templates:")
        for name in ASCIIArtGenerator.list_templates():
            print(f"  - {name}")
        return

    if args.ascii:
        # Try to match prompt to template
        prompt_lower = args.prompt.lower()
        best_match = "portal"
        for template in ASCIIArtGenerator.list_templates():
            if template in prompt_lower:
                best_match = template
                break
        print(f"\n{ASCIIArtGenerator.get_art(best_match)}")
        return

    # Generate actual image
    from pathlib import Path
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent.parent / ".env")

    provider = ImageProvider.OPENAI_DALLE if args.provider == "openai_dalle" else ImageProvider.REPLICATE
    generator = BackroomsImageGenerator(
        provider=provider,
        output_dir=str(Path(__file__).parent.parent.parent / "images")
    )

    print(f"Generating image with {args.provider}...")
    print(f"Prompt: {args.prompt}")
    print(f"Style: {args.style}")

    result = await generator.generate(
        prompt=args.prompt,
        style_preset=args.style,
        size=args.size
    )

    if result:
        print(f"\nImage saved to: {result}")
    else:
        print("\nImage generation failed. Falling back to ASCII art:")
        print(ASCIIArtGenerator.get_art("consciousness"))


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
