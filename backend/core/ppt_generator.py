"""
PPT Generator Module
Generates PowerPoint (.pptx) files from outline data with optional AI-generated images.
Uses python-pptx for slide creation and the image_generator module for visuals.
"""

import io
import os
from typing import Optional, List, Dict, Any
from pathlib import Path
from datetime import datetime

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

from schemas.outline import Outline, Section, Slide
from core.image_generator import BaseImageGenerator


# ---- Color Palettes ----
THEME_COLORS = {
    "business": {
        "primary": RGBColor(0x1B, 0x3A, 0x5C),     # Navy
        "secondary": RGBColor(0x2E, 0x86, 0xAB),   # Teal
        "accent": RGBColor(0xF4, 0x8C, 0x06),      # Orange
        "background": RGBColor(0xFF, 0xFF, 0xFF),  # White
        "text": RGBColor(0x33, 0x33, 0x33),         # Dark Gray
        "light": RGBColor(0xE8, 0xEC, 0xF0),       # Light Gray
    },
    "academic": {
        "primary": RGBColor(0x2C, 0x3E, 0x50),     # Dark Blue
        "secondary": RGBColor(0x34, 0x49, 0x5E),   # Midnight Blue
        "accent": RGBColor(0xE7, 0x4C, 0x3C),      # Red
        "background": RGBColor(0xFF, 0xFF, 0xFF),
        "text": RGBColor(0x2C, 0x3E, 0x50),
        "light": RGBColor(0xEC, 0xF0, 0xF1),
    },
    "tech": {
        "primary": RGBColor(0x0D, 0x22, 0x2D),     # Dark
        "secondary": RGBColor(0x00, 0xD2, 0xFF),   # Cyan
        "accent": RGBColor(0x7B, 0x2F, 0xBF),       # Purple
        "background": RGBColor(0xFA, 0xFA, 0xFA),
        "text": RGBColor(0x1A, 0x1A, 0x2E),
        "light": RGBColor(0xE0, 0xE0, 0xE0),
    },
    "creative": {
        "primary": RGBColor(0xFF, 0x6B, 0x6B),     # Coral
        "secondary": RGBColor(0x4E, 0xC0, 0x84),   # Green
        "accent": RGBColor(0xFC, 0xC7, 0x5B),      # Gold
        "background": RGBColor(0xFD, 0xF7, 0xF2),
        "text": RGBColor(0x3D, 0x3D, 0x3D),
        "light": RGBColor(0xFF, 0xF0, 0xEB),
    },
}


class PPTGenerator:
    """
    Generates PowerPoint presentations from outline data.
    Optionally integrates AI image generation for slide backgrounds/illustrations.
    """

    def __init__(
        self,
        image_generator: Optional[BaseImageGenerator] = None,
        theme: str = "business",
        slide_width: float = 13.333,  # 16:9 widescreen
        slide_height: float = 7.5,
    ):
        self.image_generator = image_generator
        self.theme = theme
        self.slide_width = Inches(slide_width)
        self.slide_height = Inches(slide_height)
        self.colors = THEME_COLORS.get(theme, THEME_COLORS["business"])
        self._section_counter = 0

    def generate(
        self,
        outline: Outline,
        include_images: bool = False,
        output_path: Optional[str] = None,
    ) -> bytes:
        """
        Generate a complete PPTX file from an outline.

        Args:
            outline: The Outline object with sections and slides.
            include_images: Whether to generate AI images for slides.
            output_path: Optional file path to save the PPTX.

        Returns:
            Bytes of the generated PPTX file.
        """
        prs = Presentation()
        prs.slide_width = self.slide_width
        prs.slide_height = self.slide_height

        # ---- Title Slide ----
        self._add_title_slide(prs, outline.title)

        # ---- Collect all slides ----
        all_slides: List[Slide] = []
        for section in outline.sections:
            all_slides.extend(section.slides)

        # ---- Generate images if requested ----
        slide_images: List[Optional[Any]] = [None] * len(all_slides)
        if include_images and self.image_generator:
            print(f"[PPTGen] Generating images for {len(all_slides)} slides...")
            titles = [s.title for s in all_slides]
            contents = [s.content for s in all_slides]
            slide_images = self.image_generator.generate_slide_images(
                titles, contents, theme=self.theme
            )

        # ---- Section divider slides + content slides ----
        for section in outline.sections:
            # Section divider slide
            self._add_section_slide(prs, section.title)

            for i, slide in enumerate(section.slides):
                global_idx = all_slides.index(slide)
                img = slide_images[global_idx] if global_idx < len(slide_images) else None
                self._add_content_slide(prs, slide, section.title, img)

        # ---- Save ----
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            prs.save(str(output_path))
            print(f"[PPTGen] Saved PPTX to {output_path}")

        # Return bytes
        buffer = io.BytesIO()
        prs.save(buffer)
        buffer.seek(0)
        return buffer.read()

    def _add_title_slide(self, prs: Presentation, title: str):
        """Add a visually appealing title slide."""
        slide_layout = prs.slide_layouts[6]  # Blank layout
        slide = prs.slides.add_slide(slide_layout)

        # Background
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = self.colors["primary"]

        # Decorative shape
        left = Inches(0)
        top = Inches(5.5)
        width = self.slide_width
        height = Inches(2)
        shape = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, left, top, width, height
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = self.colors["secondary"]
        shape.line.fill.background()

        # Title text
        txBox = slide.shapes.add_textbox(
            Inches(1.5), Inches(2), Inches(10.3), Inches(2.5)
        )
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(44)
        p.font.bold = True
        p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        p.alignment = PP_ALIGN.LEFT

        # Subtitle
        txBox2 = slide.shapes.add_textbox(
            Inches(1.5), Inches(4.5), Inches(10.3), Inches(0.8)
        )
        tf2 = txBox2.text_frame
        p2 = tf2.paragraphs[0]
        p2.text = f"Generated by PPT LLM Platform · {datetime.now().strftime('%Y-%m-%d')}"
        p2.font.size = Pt(14)
        p2.font.color.rgb = RGBColor(0xCC, 0xCC, 0xCC)
        p2.alignment = PP_ALIGN.LEFT

    def _add_section_slide(self, prs: Presentation, section_title: str):
        """Add a section divider slide."""
        slide_layout = prs.slide_layouts[6]  # Blank
        slide = prs.slides.add_slide(slide_layout)

        # Background
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = self.colors["light"]

        # Left accent bar
        shape = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(0), Inches(0), Inches(0.15), self.slide_height
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = self.colors["secondary"]
        shape.line.fill.background()

        # Section number – simple counter
        self._section_counter += 1
        section_num = self._section_counter

        # Circle with section number
        circle = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(1.5), Inches(2.2), Inches(1.2), Inches(1.2)
        )
        circle.fill.solid()
        circle.fill.fore_color.rgb = self.colors["primary"]
        circle.line.fill.background()
        tf_c = circle.text_frame
        tf_c.word_wrap = False
        p_c = tf_c.paragraphs[0]
        p_c.text = str(section_num)
        p_c.font.size = Pt(36)
        p_c.font.bold = True
        p_c.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        p_c.alignment = PP_ALIGN.CENTER

        # Section title
        txBox = slide.shapes.add_textbox(
            Inches(3.2), Inches(2.3), Inches(8), Inches(1)
        )
        tf = txBox.text_frame
        p = tf.paragraphs[0]
        p.text = section_title
        p.font.size = Pt(36)
        p.font.bold = True
        p.font.color.rgb = self.colors["primary"]
        p.alignment = PP_ALIGN.LEFT

    def _add_content_slide(
        self,
        prs: Presentation,
        slide_obj: Slide,
        section_title: str,
        image: Optional[Any] = None,
    ):
        """Add a content slide with title, bullet points, and optional image."""
        slide_layout = prs.slide_layouts[6]  # Blank
        slide = prs.slides.add_slide(slide_layout)

        # Background
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = self.colors["background"]

        # Top accent line
        shape = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(0), Inches(0), self.slide_width, Inches(0.08)
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = self.colors["secondary"]
        shape.line.fill.background()

        # Section breadcrumb
        txBox_bread = slide.shapes.add_textbox(
            Inches(0.8), Inches(0.3), Inches(11), Inches(0.5)
        )
        tf_b = txBox_bread.text_frame
        p_b = tf_b.paragraphs[0]
        p_b.text = f"▸ {section_title}"
        p_b.font.size = Pt(11)
        p_b.font.color.rgb = self.colors["secondary"]

        # Slide title
        txBox_title = slide.shapes.add_textbox(
            Inches(0.8), Inches(0.9), Inches(11.5), Inches(1.0)
        )
        tf_t = txBox_title.text_frame
        tf_t.word_wrap = True
        p_t = tf_t.paragraphs[0]
        p_t.text = slide_obj.title
        p_t.font.size = Pt(28)
        p_t.font.bold = True
        p_t.font.color.rgb = self.colors["primary"]
        p_t.alignment = PP_ALIGN.LEFT

        # Content area
        if image:
            # With image: image on right, text on left
            # Insert image
            img_stream = io.BytesIO()
            image.save(img_stream, format="PNG")
            img_stream.seek(0)

            pic = slide.shapes.add_picture(
                img_stream,
                Inches(7.0), Inches(2.2),
                Inches(5.5), Inches(4.5)
            )

            # Content bullets on left
            txBox_content = slide.shapes.add_textbox(
                Inches(0.8), Inches(2.2), Inches(5.8), Inches(5.0)
            )
        else:
            # Full width content
            txBox_content = slide.shapes.add_textbox(
                Inches(0.8), Inches(2.2), Inches(11.5), Inches(5.0)
            )

        tf_content = txBox_content.text_frame
        tf_content.word_wrap = True

        for i, point in enumerate(slide_obj.content):
            if i == 0:
                p = tf_content.paragraphs[0]
            else:
                p = tf_content.add_paragraph()

            p.text = f"• {point}"
            p.font.size = Pt(16)
            p.font.color.rgb = self.colors["text"]
            p.space_after = Pt(12)
            p.level = 0

        # Page number
        slide_num = len([s for s in prs.slides if "page_num" not in str(s.shapes)])
        txBox_num = slide.shapes.add_textbox(
            Inches(11.5), Inches(7.0), Inches(1.5), Inches(0.4)
        )
        tf_num = txBox_num.text_frame
        p_num = tf_num.paragraphs[0]
        p_num.text = str(slide_num)
        p_num.font.size = Pt(10)
        p_num.font.color.rgb = self.colors["secondary"]
        p_num.alignment = PP_ALIGN.RIGHT


def generate_pptx_from_outline(
    outline: Outline,
    theme: str = "business",
    include_images: bool = False,
    image_provider: str = "nanobanana",
    output_path: Optional[str] = None,
) -> bytes:
    """
    Convenience function to generate PPTX from an outline.

    Args:
        outline: The outline data.
        theme: Color theme (business, academic, tech, creative).
        include_images: Whether to generate AI images.
        image_provider: Image generation provider name.
        output_path: Optional save path.

    Returns:
        PPTX file bytes.
    """
    img_gen = None
    if include_images:
        from core.image_generator import ImageGeneratorFactory
        img_gen = ImageGeneratorFactory.create_from_config()

    generator = PPTGenerator(image_generator=img_gen, theme=theme)
    return generator.generate(outline, include_images=include_images, output_path=output_path)