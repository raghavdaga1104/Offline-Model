#!/usr/bin/env python3
"""
Batch SCADA Processing with Local LLaVA
Process entire folders - 100% offline and free
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Any
from local_pipeline import SCADAExtractorLocal


class LocalBatchProcessor:
    """Process multiple SCADA screenshots with local LLaVA"""
    
    def __init__(self):
        self.extractor = SCADAExtractorLocal()
    
    def process_directory(self, 
                         input_dir: str, 
                         output_dir: str,
                         file_extensions: List[str] = ['.png', '.jpg', '.jpeg']) -> Dict[str, Any]:
        """
        Process all images in a directory
        
        Args:
            input_dir: Directory containing HMI screenshots
            output_dir: Directory to save results
            file_extensions: List of valid image extensions
            
        Returns:
            Summary of processed files
        """
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Find all image files
        image_files = []
        for ext in file_extensions:
            image_files.extend(input_path.glob(f"*{ext}"))
            image_files.extend(input_path.glob(f"*{ext.upper()}"))
        
        print(f"Found {len(image_files)} image files")
        print("=" * 80)
        print("⚠️  Note: Local processing is SLOW (~30-60s per image)")
        print(f"   Estimated time: {len(image_files) * 45 / 60:.1f} minutes")
        print("=" * 80)
        print()
        
        results = {
            "processed_files": [],
            "failed_files": [],
            "summary": {}
        }
        
        # Process each file
        for idx, image_file in enumerate(image_files, 1):
            print(f"\n[{idx}/{len(image_files)}] Processing: {image_file.name}")
            
            try:
                # Extract metadata
                metadata = self.extractor.extract_metadata(str(image_file))
                
                # Save individual JSON
                output_json = output_path / f"{image_file.stem}_metadata.json"
                self.extractor.save_metadata(metadata, str(output_json))
                
                results["processed_files"].append({
                    "filename": image_file.name,
                    "output": str(output_json),
                    "tags_count": len(metadata.get("tags", [])),
                    "equipment_count": len(metadata.get("equipment", []))
                })
                
                print(f"  ✅ Extracted {len(metadata.get('tags', []))} tags, "
                      f"{len(metadata.get('equipment', []))} equipment items")
                
            except Exception as e:
                print(f"  ❌ Failed: {e}")
                results["failed_files"].append({
                    "filename": image_file.name,
                    "error": str(e)
                })
        
        # Generate combined summary
        self._generate_combined_summary(results, output_path)
        
        return results
    
    def _generate_combined_summary(self, results: Dict[str, Any], output_path: Path):
        """Generate summary across all processed files"""
        
        summary_file = output_path / "processing_summary.json"
        
        # Calculate statistics
        total_tags = sum(f["tags_count"] for f in results["processed_files"])
        total_equipment = sum(f["equipment_count"] for f in results["processed_files"])
        
        results["summary"] = {
            "total_files_processed": len(results["processed_files"]),
            "total_files_failed": len(results["failed_files"]),
            "total_tags_extracted": total_tags,
            "total_equipment_extracted": total_equipment
        }
        
        # Save summary
        with open(summary_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print("\n" + "=" * 80)
        print("BATCH PROCESSING SUMMARY")
        print("=" * 80)
        print(f"✅ Files processed: {results['summary']['total_files_processed']}")
        print(f"❌ Files failed: {results['summary']['total_files_failed']}")
        print(f"📌 Total tags extracted: {results['summary']['total_tags_extracted']}")
        print(f"⚙️  Total equipment extracted: {results['summary']['total_equipment_extracted']}")
        print(f"\n💾 Summary saved to: {summary_file}")


def main():
    """Main function for batch processing"""
    
    import sys
    
    print("=" * 80)
    print("SCADA Batch Processor - Local LLaVA (100% FREE & OFFLINE)")
    print("=" * 80)
    print()
    
    if len(sys.argv) < 3:
        print("Usage: python local_batch.py <input_dir> <output_dir>")
        print("\nExample:")
        print("  python local_batch.py ./screenshots ./output")
        print("\n✅ 100% FREE")
        print("✅ Runs OFFLINE")
        print("✅ No rate limits")
        print("⚠️  SLOW: ~30-60 seconds per image")
        print("\nMake sure Ollama is running:")
        print("  ollama serve")
        return
    
    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    
    if not os.path.exists(input_dir):
        print(f"❌ Error: Input directory not found: {input_dir}")
        return
    
    print(f"Input directory: {input_dir}")
    print(f"Output directory: {output_dir}")
    print()
    
    try:
        processor = LocalBatchProcessor()
        results = processor.process_directory(input_dir, output_dir)
        
        print("\n✅ Batch processing complete!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
