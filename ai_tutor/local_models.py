import torch
from transformers import GPT2LMHeadModel, GPT2Tokenizer
import gc
import logging

logging.getLogger("transformers").setLevel(logging.ERROR)

class LocalModelManager:
    def __init__(self):
        self.models = {}
        self.current_model = None
        self.model_loaded = False
        
    def load_fast_model(self):
        """Load DistilGPT-2 - works on any hardware"""
        try:
            print("Loading DistilGPT-2 for local generation...")
            
            # Load tokenizer
            tokenizer = GPT2Tokenizer.from_pretrained('distilgpt2')
            tokenizer.pad_token = tokenizer.eos_token
            
            # Load model with optimizations
            model = GPT2LMHeadModel.from_pretrained(
                'distilgpt2',
                torch_dtype=torch.float32,  # Use float32 for compatibility
            )
            
            # Move to GPU if available, else CPU
            if torch.cuda.is_available():
                print("Using GPU for local model")
                model = model.cuda()
            else:
                print("Using CPU for local model")
                model = model.cpu()
            
            self.models['fast'] = {
                'model': model, 
                'tokenizer': tokenizer,
                'name': 'DistilGPT-2'
            }
            self.current_model = 'fast'
            self.model_loaded = True
            
            print("✓ Local model loaded successfully")
            return True
            
        except Exception as e:
            print(f"✗ Failed to load local model: {e}")
            return False
    
    def generate_local_content(self, prompt, max_tokens=200):
        """Generate content using local model"""
        if not self.model_loaded:
            if not self.load_fast_model():
                return None
        
        try:
            model_data = self.models[self.current_model]
            tokenizer = model_data['tokenizer']
            model = model_data['model']
            
            # Tokenize input
            inputs = tokenizer.encode(prompt, return_tensors="pt")
            
            # Move to appropriate device
            device = next(model.parameters()).device
            inputs = inputs.to(device)
            
            # Generate with conservative settings
            with torch.no_grad():
                outputs = model.generate(
                    inputs,
                    max_new_tokens=max_tokens,
                    temperature=0.8,
                    do_sample=True,
                    pad_token_id=tokenizer.eos_token_id,
                    repetition_penalty=1.1,
                    num_return_sequences=1
                )
            
            # Decode response
            response = tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract only the generated part (after prompt)
            generated_content = response[len(prompt):].strip()
            
            # Basic cleanup
            generated_content = self.clean_generated_text(generated_content)
            
            return generated_content
            
        except Exception as e:
            print(f"Local generation failed: {e}")
            return None
    
    def clean_generated_text(self, text):
        """Clean up generated text"""
        if not text:
            return text
        
        # Remove common artifacts
        clean_text = text.split('\n\n')[0]  # Take first paragraph
        clean_text = clean_text.split('Explanation:')[0]  # Remove extra sections
        clean_text = clean_text.split('Note:')[0]
        
        # Ensure reasonable length
        if len(clean_text) > 500:
            clean_text = clean_text[:497] + "..."
        
        return clean_text.strip()
    
    def clear_memory(self):
        """Clear GPU memory aggressively"""
        try:
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
                torch.cuda.synchronize()
            
            # Clear model references
            if self.models:
                for model_data in self.models.values():
                    if 'model' in model_data:
                        del model_data['model']
                self.models.clear()
            
            self.model_loaded = False
            gc.collect()
            
        except Exception as e:
            print(f"Memory cleanup warning: {e}") 