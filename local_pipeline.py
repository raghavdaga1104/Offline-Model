#!/usr/bin/env python3
"""
SCADA Metadata Extractor - Local LLaVA Version
100% FREE - Runs offline, no API keys needed
Requires: Ollama + LLaVA model
"""

import os
import json
import sys
import base64
from pathlib import Path
import requests


class SCADAExtractorLocal:
    """Extract SCADA metadata using local LLaVA model"""
    
    def __init__(self, ollama_url: str = "http://localhost:11434"):
        self.ollama_url = ollama_url
        self._check_ollama_running()
    
    def _check_ollama_running(self):
        """Verify Ollama is accessible"""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=2)
            if response.status_code == 200:
                models = response.json().get('models', [])
                has_llava = any('llava' in m.get('name', '') for m in models)
                if not has_llava:
                    print("⚠️  Warning: LLaVA model not found")
                    print("   Run: ollama pull llava")
        except requests.exceptions.ConnectionError:
            raise Exception(
                "Cannot connect to Ollama!\n"
                "Make sure Ollama is running:\n"
                "  1. Install from: https://ollama.ai\n"
                "  2. Run: ollama serve\n"
                "  3. In another terminal: ollama pull llava"
            )
    
    def extract_metadata(self, image_path: str, unit_area: str = None) -> dict:
        """Extract metadata from SCADA screenshot"""
        
        print(f"🔍 Processing: {image_path}")
        print("   Using local LLaVA model (offline)...")
        
        # Encode image to base64
        with open(image_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')
        
        unit_context = f"This screen is for unit/area: {unit_area}\n" if unit_area else ""
        
        prompt = f"""You are analyzing a SCADA HMI screenshot to extract structured metadata.

{unit_context}
Analyze this process mimic diagram and extract information in JSON format:

{{
  "screen_metadata": {{
    "screen_id": "identified screen name",
    "unit_area": "process unit",
    "screen_type": "overview/detail/control"
  }},
  
  "tags": [
    {{
      "tag_id": "full tag identifier like XV695PPT",
      "tag_type": "valve/sensor/indicator",
      "description": "purpose",
      "location": "position"
    }}
  ],
  
  "equipment": [
    {{
      "equipment_id": "equipment name like TK-60Pt",
      "equipment_type": "tank/vessel/pump/heat exchanger",
      "description": "purpose"
    }}
  ],
  
  "operator_actions": [
    {{
      "control_id": "button identifier",
      "action": "START/STOP/RESET",
      "label": "button text"
    }}
  ]
}}

Extract ALL visible valve IDs, equipment names, and control buttons.
Return ONLY valid JSON, no other text."""

        print("   ⏳ Analyzing (this may take 30-60 seconds)...")
        
        try:
            # Call Ollama API
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": "llava",
                    "prompt": prompt,
                    "images": [image_data],
                    "stream": False
                },
                timeout=120  # 2 minutes timeout
            )
            
            if response.status_code != 200:
                raise Exception(f"Ollama error: {response.text}")
            
            result = response.json()
            text = result.get('response', '')
            
            # Parse JSON from response
            text = text.strip()
            if text.startswith("```json"):
                text = text[7:]
            elif text.startswith("```"):
                text = text[3:]
            
            if text.endswith("```"):
                text = text[:-3]
            
            text = text.strip()
            
            metadata = json.loads(text)
            return metadata
            
        except requests.exceptions.Timeout:
            raise Exception("Request timed out. LLaVA is slower on complex images.")
        except json.JSONDecodeError as e:
            print(f"⚠️  JSON parsing error: {e}")
            print(f"   Raw response: {text[:200]}...")
            raise Exception("Failed to parse JSON from LLaVA response")
    
    def save_metadata(self, metadata: dict, output_path: str):
        """Save metadata to JSON file"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        print(f"💾 Saved to: {output_path}")
    
    def generate_summary_report(self, metadata: dict) -> str:
        """Generate text summary of extracted data"""
        report = []
        report.append("=" * 80)
        report.append("SCADA HMI METADATA EXTRACTION REPORT (Local)")
        report.append("=" * 80)
        report.append("")
        
        if "screen_metadata" in metadata:
            sm = metadata["screen_metadata"]
            report.append("SCREEN INFORMATION:")
            report.append(f"  Screen ID: {sm.get('screen_id', 'N/A')}")
            report.append(f"  Unit/Area: {sm.get('unit_area', 'N/A')}")
            report.append("")
        
        if "tags" in metadata:
            report.append(f"TAGS: {len(metadata['tags'])} identified")
            for tag in metadata['tags'][:10]:
                report.append(f"  - {tag.get('tag_id', 'N/A')}: {tag.get('tag_type', 'N/A')}")
            if len(metadata['tags']) > 10:
                report.append(f"  ... and {len(metadata['tags']) - 10} more")
            report.append("")
        
        if "equipment" in metadata:
            report.append(f"EQUIPMENT: {len(metadata['equipment'])} identified")
            for eq in metadata['equipment']:
                report.append(f"  - {eq.get('equipment_id', 'N/A')}: {eq.get('equipment_type', 'N/A')}")
            report.append("")
        
        report.append("=" * 80)
        return "\n".join(report)


def main():
    """Main function for command-line usage"""
    
    print("=" * 80)
    print("SCADA HMI Metadata Extractor - Local LLaVA (100% FREE)")
    print("=" * 80)
    print()
    
    if len(sys.argv) < 2:
        print("Usage: python local_pipeline.py <scada_screenshot.png>")
        print("\nSetup:")
        print("  1. Install Ollama: https://ollama.ai")
        print("  2. Download model: ollama pull llava")
        print("  3. Start service: ollama serve (in another terminal)")
        print("  4. Run: python local_pipeline.py your_image.png")
        print("\n✅ 100% FREE")
        print("✅ Runs OFFLINE (no internet needed)")
        print("✅ No API keys required")
        print("⚠️  Slower than cloud APIs (30-60s per image)")
        return
    
    image_path = sys.argv[1]
    
    if not os.path.exists(image_path):
        print(f"❌ Error: File not found: {image_path}")
        return
    
    try:
        # Initialize extractor
        extractor = SCADAExtractorLocal()
        
        # Extract metadata
        metadata = extractor.extract_metadata(image_path)
        
        # Save JSON
        output_json = image_path.replace('.png', '_metadata.json')
        output_json = output_json.replace('.jpg', '_metadata.json')
        output_json = output_json.replace('.jpeg', '_metadata.json')
        extractor.save_metadata(metadata, output_json)
        
        # Print report
        report = extractor.generate_summary_report(metadata)
        print("\n" + report)
        
        print(f"\n✅ Complete! Check {output_json}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("  - Make sure Ollama is running: ollama serve")
        print("  - Check LLaVA is installed: ollama list")
        print("  - Install if needed: ollama pull llava")


if __name__ == "__main__":
    main()
