#!/usr/bin/env python3
"""
Embed all markdown files using the best small embedding models from 2025.
Uses the fastest static embedding models for CPU efficiency.
"""

import os
import json
import numpy as np
from pathlib import Path
import hashlib
from typing import List, Dict, Any
import pickle
from datetime import datetime

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    print("sentence-transformers not available. Install with: pip install sentence-transformers")

def get_md_files():
    """Get all markdown files using babashka fs glob equivalent."""
    md_files = []
    for root, dirs, files in os.walk("."):
        for file in files:
            if file.endswith(".md"):
                md_files.append(os.path.join(root, file))
    return sorted(md_files)

def read_markdown_content(file_path: str) -> str:
    """Read markdown file content safely."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return ""

def create_embedding_index(files: List[str], model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
    """Create embeddings for all markdown files."""
    
    if not SENTENCE_TRANSFORMERS_AVAILABLE:
        print("Cannot create embeddings without sentence-transformers")
        return None
    
    print(f"Loading model: {model_name}")
    model = SentenceTransformer(model_name, device="cpu")
    
    embeddings_data = {
        "model_name": model_name,
        "created_at": datetime.now().isoformat(),
        "files": [],
        "embeddings": [],
        "metadata": {}
    }
    
    print(f"Processing {len(files)} markdown files...")
    
    for i, file_path in enumerate(files):
        print(f"Processing {i+1}/{len(files)}: {file_path}")
        
        content = read_markdown_content(file_path)
        if not content.strip():
            continue
            
        # Create embedding
        embedding = model.encode(content, convert_to_tensor=False, normalize_embeddings=True)
        
        # File metadata
        file_stats = os.stat(file_path)
        metadata = {
            "file_path": file_path,
            "size_bytes": file_stats.st_size,
            "modified_time": file_stats.st_mtime,
            "content_hash": hashlib.md5(content.encode()).hexdigest(),
            "content_length": len(content),
            "embedding_dim": len(embedding)
        }
        
        embeddings_data["files"].append(file_path)
        embeddings_data["embeddings"].append(embedding.tolist())
        embeddings_data["metadata"][file_path] = metadata
    
    return embeddings_data

def save_embeddings(embeddings_data: Dict[str, Any], output_file: str = "markdown_embeddings.pkl"):
    """Save embeddings to file."""
    print(f"Saving embeddings to {output_file}")
    with open(output_file, 'wb') as f:
        pickle.dump(embeddings_data, f)
    
    # Also save a JSON summary (without embeddings for readability)
    summary = {
        "model_name": embeddings_data["model_name"],
        "created_at": embeddings_data["created_at"],
        "total_files": len(embeddings_data["files"]),
        "files": embeddings_data["files"],
        "metadata": embeddings_data["metadata"]
    }
    
    summary_file = output_file.replace('.pkl', '_summary.json')
    with open(summary_file, 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"Summary saved to {summary_file}")

def test_multiple_models():
    """Test multiple small embedding models and compare performance."""
    
    if not SENTENCE_TRANSFORMERS_AVAILABLE:
        print("sentence-transformers required for embedding")
        return
    
    # Best small models from 2025 research
    models_to_test = [
        "sentence-transformers/all-MiniLM-L6-v2",  # Fast baseline
        "BAAI/bge-base-en-v1.5",  # High performance small model
        # "sentence-transformers/static-retrieval-mrl-en-v1",  # 400x faster (if available)
    ]
    
    # Get a subset of files for testing
    all_files = get_md_files()
    core_files = [f for f in all_files if not "node_modules" in f][:10]  # Test on core files only
    
    results = {}
    
    for model_name in models_to_test:
        try:
            print(f"\n=== Testing {model_name} ===")
            embeddings_data = create_embedding_index(core_files, model_name)
            
            if embeddings_data:
                output_file = f"embeddings_{model_name.replace('/', '_').replace('-', '_')}.pkl"
                save_embeddings(embeddings_data, output_file)
                
                results[model_name] = {
                    "files_processed": len(embeddings_data["files"]),
                    "embedding_dim": len(embeddings_data["embeddings"][0]) if embeddings_data["embeddings"] else 0,
                    "output_file": output_file
                }
                
        except Exception as e:
            print(f"Error with {model_name}: {e}")
            results[model_name] = {"error": str(e)}
    
    # Save test results
    with open("embedding_test_results.json", 'w') as f:
        json.dump(results, f, indent=2)
    
    print("\n=== Test Results ===")
    for model, result in results.items():
        print(f"{model}: {result}")

def main():
    """Main execution function."""
    print("Markdown Embedding Pipeline - 2025 Edition")
    print("=" * 50)
    
    # Get all markdown files
    md_files = get_md_files()
    core_files = [f for f in md_files if "node_modules" not in f]
    
    print(f"Found {len(md_files)} total markdown files")
    print(f"Found {len(core_files)} core project markdown files (excluding node_modules)")
    
    if not SENTENCE_TRANSFORMERS_AVAILABLE:
        print("\nTo use this script, install sentence-transformers:")
        print("pip install sentence-transformers")
        return
    
    # Create embeddings for core files using the best small model
    print(f"\nCreating embeddings for {len(core_files)} core files...")
    embeddings_data = create_embedding_index(core_files, "sentence-transformers/all-MiniLM-L6-v2")
    
    if embeddings_data:
        save_embeddings(embeddings_data, "core_markdown_embeddings.pkl")
        print(f"\nEmbeddings created successfully!")
        print(f"Model: {embeddings_data['model_name']}")
        print(f"Files processed: {len(embeddings_data['files'])}")
        print(f"Embedding dimension: {len(embeddings_data['embeddings'][0]) if embeddings_data['embeddings'] else 0}")
    
    # Test multiple models for comparison
    print("\nTesting multiple embedding models...")
    test_multiple_models()

if __name__ == "__main__":
    main()