#!/usr/bin/env python3
"""
Personal AI Assistant powered by Google Gemini
A powerful CLI assistant that uses Gemini API for intelligent responses
"""

import os
import json
import sys
from datetime import datetime
from pathlib import Path

try:
    import google.generativeai as genai
except ImportError:
    print("ERROR: google-generativeai package not installed!")
    print("Install it using: pip install google-generativeai")
    sys.exit(1)


class GeminiAssistant:
    """Personal AI Assistant powered by Google Gemini"""
    
    def __init__(self, api_key="AIzaSyDd0NU-zNAeDKmkdsm2kGO-iujJK6hUj-U", memory_file="gemini_memory.json"):
        self.memory_file = Path("D:/exam/ML") / memory_file
        self.conversation_history = []
        self.user_profile = {}
        self.running = True
        
        # Configure Gemini
        if api_key is None:
            api_key = os.environ.get('GEMINI_API_KEY')
        
        if not api_key:
            print("\n⚠️  WARNING: No API key found!")
            print("Please set your Gemini API key in one of these ways:")
            print("1. Set environment variable: GEMINI_API_KEY")
            print("2. Pass it when creating the assistant")
            print("\nGet your API key from: https://makersuite.google.com/app/apikey\n")
            
            api_key = input("Enter your Gemini API key (or press Enter to exit): ").strip()
            if not api_key:
                sys.exit(1)
        
        try:
            genai.configure(api_key=api_key)
            
            # Initialize the model
            self.model = genai.GenerativeModel('gemini-2.5-flash')
            self.chat = self.model.start_chat(history=[])
            
            print("✅ Successfully connected to Gemini API!")
        except Exception as e:
            print(f"❌ Failed to initialize Gemini: {e}")
            sys.exit(1)
        
        # Load memory
        self.load_memory()
        
        # System prompt for context
        self.system_context = self._build_system_context()
    
    def _build_system_context(self):
        """Build system context for Gemini"""
        context = """You are a helpful personal AI assistant running in a command-line interface. 
Your name is GeminiAssist. You are friendly, concise, and professional.

Key capabilities:
- Answer questions on any topic
- Help with coding and technical problems
- Assist with writing and creative tasks
- Perform calculations and data analysis
- Remember user preferences and context
- Provide recommendations and advice
- Create files and directories based on user requests

Guidelines:
- Be conversational but professional
- Keep responses concise for CLI readability
- Remember previous conversation context
- Ask clarifying questions when needed
- Format code blocks clearly
- Use emojis sparingly for emphasis
"""
        
        if self.user_profile.get('name'):
            context += f"\n\nUser's name: {self.user_profile['name']}"
        
        if self.user_profile.get('preferences'):
            prefs = ', '.join(self.user_profile['preferences'])
            context += f"\nUser preferences: {prefs}"
        
        return context
    
    def load_memory(self):
        """Load conversation history and user profile"""
        if self.memory_file.exists():
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.user_profile = data.get('user_profile', {})
                    # Load recent conversations
                    recent = data.get('recent_conversations', [])[-10:]
                    self.conversation_history = recent
                    
                print(f"📂 Loaded memory from {self.memory_file.name}")
            except Exception as e:
                print(f"⚠️  Could not load memory: {e}")
    
    def save_memory(self):
        """Save conversation history and user profile"""
        try:
            # Keep only last 50 conversations
            recent = self.conversation_history[-50:]
            
            data = {
                'user_profile': self.user_profile,
                'recent_conversations': recent,
                'last_updated': datetime.now().isoformat()
            }
            
            self.memory_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            print(f"⚠️  Could not save memory: {e}")
    
    def create_file(self, filepath, content=""):
        """Create a file with specified content"""
        try:
            file_path = Path(filepath)
            
            # Create parent directories if they don't exist
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Create the file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return f"✅ Successfully created file: {file_path}"
        
        except Exception as e:
            return f"❌ Failed to create file: {str(e)}"
    
    def process_file_creation_request(self, user_input):
        """Process natural language file creation requests"""
        # Ask Gemini to understand and extract file creation details
        prompt = f"""The user wants to create a file. Parse this request and extract:
1. The file path (including directory if specified)
2. The content that should be written to the file (if any)

User request: {user_input}

Respond ONLY in this JSON format (no extra text):
{{
    "action": "create_file",
    "filepath": "the/full/path/to/file.ext",
    "content": "the file content here"
}}

If the user doesn't specify content, use empty string.
If the directory is not specified, use "D:/exam/ML/" as default directory."""

        try:
            response = self.chat.send_message(prompt)
            response_text = response.text.strip()
            
            # Extract JSON from response
            if '```json' in response_text:
                json_str = response_text.split('```json')[1].split('```')[0].strip()
            elif '```' in response_text:
                json_str = response_text.split('```')[1].split('```')[0].strip()
            else:
                json_str = response_text
            
            file_info = json.loads(json_str)
            
            if file_info.get('action') == 'create_file':
                filepath = file_info.get('filepath', '')
                content = file_info.get('content', '')
                
                # If path is relative, make it absolute in default directory
                if not Path(filepath).is_absolute():
                    filepath = Path("D:/exam/ML") / filepath
                
                return self.create_file(filepath, content)
            
        except Exception as e:
            return f"❌ Could not process file creation request: {str(e)}"
        
        return None
    
    def process_command(self, user_input):
        """Process special commands"""
        cmd = user_input.lower().strip()
        
        # Built-in commands
        if cmd in ['exit', 'quit', 'bye', 'goodbye']:
            self.running = False
            return "Goodbye! 👋 It was great talking with you. Your conversation has been saved."
        
        elif cmd == 'help':
            return self.show_help()
        
        elif cmd == 'clear':
            self.conversation_history = []
            self.chat = self.model.start_chat(history=[])
            return "✅ Conversation history cleared!"
        
        elif cmd == 'memory':
            return self.show_memory()
        
        elif cmd.startswith('myname '):
            name = user_input[7:].strip()
            self.user_profile['name'] = name
            self.save_memory()
            return f"Nice to meet you, {name}! I'll remember your name. 😊"
        
        elif cmd == 'stats':
            return self.show_statistics()
        
        elif cmd == 'export':
            return self.export_conversation()
        
        return None  # Not a command
    
    def get_gemini_response(self, user_input):
        """Get response from Gemini API"""
        try:
            # Add context for first message
            if len(self.conversation_history) == 0:
                full_input = f"{self.system_context}\n\nUser: {user_input}"
            else:
                full_input = user_input
            
            # Send message to Gemini
            response = self.chat.send_message(full_input)
            
            return response.text
        
        except Exception as e:
            return f"❌ Error communicating with Gemini: {str(e)}"
    
    def show_help(self):
        """Display help information"""
        help_text = """
╔══════════════════════════════════════════════════════════╗
║           GeminiAssist - Personal AI Assistant           ║
╚══════════════════════════════════════════════════════════╝

🤖 POWERED BY: Google Gemini AI

💬 CONVERSATION:
  Just type naturally and I'll respond intelligently!
  I can help with:
  • Answering questions on any topic
  • Writing code and solving technical problems
  • Creative writing and content generation
  • Data analysis and calculations
  • Recommendations and advice
  • And much more!

⚡ SPECIAL COMMANDS:
  help        - Show this help message
  myname      - Set your name (e.g., "myname John")
  memory      - Show what I remember about you
  stats       - Show conversation statistics
  clear       - Clear conversation history
  export      - Export conversation to file
  exit/quit   - Exit the assistant

📁 FILE OPERATIONS:
  Just ask naturally! Examples:
  • "Create a file named test.py in D:/exam/ML"
  • "Create a Python script called hello.py with a hello world program"
  • "Make a new file config.json with default settings"

💡 TIPS:
  • I remember our conversation context
  • I can write code, explain concepts, help with tasks
  • Ask me to format output in specific ways
  • I work best with clear, specific questions

╔══════════════════════════════════════════════════════════╗
║          Chat naturally - I'm here to help! 🚀          ║
╚══════════════════════════════════════════════════════════╝
"""
        return help_text
    
    def show_memory(self):
        """Show user profile and preferences"""
        if not self.user_profile:
            return "I don't have any stored information about you yet.\nTell me about yourself!"
        
        memory = "\n📋 WHAT I REMEMBER ABOUT YOU:\n" + "="*60 + "\n"
        
        if self.user_profile.get('name'):
            memory += f"Name: {self.user_profile['name']}\n"
        
        if self.user_profile.get('preferences'):
            memory += f"Preferences: {', '.join(self.user_profile['preferences'])}\n"
        
        memory += f"Conversations: {len(self.conversation_history)}\n"
        memory += "="*60
        
        return memory
    
    def show_statistics(self):
        """Show conversation statistics"""
        total_msgs = len(self.conversation_history)
        
        if total_msgs == 0:
            return "No conversation statistics yet. Start chatting!"
        
        user_msgs = sum(1 for msg in self.conversation_history if msg['role'] == 'user')
        ai_msgs = sum(1 for msg in self.conversation_history if msg['role'] == 'assistant')
        
        stats = f"""
📊 CONVERSATION STATISTICS
{"="*60}
Total Messages:     {total_msgs}
Your Messages:      {user_msgs}
My Responses:       {ai_msgs}
Session Started:    {self.conversation_history[0]['timestamp'] if self.conversation_history else 'N/A'}
{"="*60}
"""
        return stats
    
    def export_conversation(self):
        """Export conversation to a text file"""
        if not self.conversation_history:
            return "No conversation to export yet!"
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"conversation_export_{timestamp}.txt"
            filepath = Path("D:/exam/ML") / filename
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("="*60 + "\n")
                f.write("GEMINI ASSISTANT CONVERSATION EXPORT\n")
                f.write("="*60 + "\n\n")
                
                for msg in self.conversation_history:
                    role = "You" if msg['role'] == 'user' else "GeminiAssist"
                    f.write(f"[{msg['timestamp']}] {role}:\n")
                    f.write(f"{msg['content']}\n\n")
                    f.write("-"*60 + "\n\n")
            
            return f"✅ Conversation exported to: {filename}"
        
        except Exception as e:
            return f"❌ Failed to export: {e}"
    
    def run(self):
        """Main conversation loop"""
        # Welcome screen
        print("\n" + "="*60)
        print("╔══════════════════════════════════════════════════════════╗")
        print("║         Welcome to GeminiAssist - Your Personal AI       ║")
        print("║              Powered by Google Gemini AI                 ║")
        print("╚══════════════════════════════════════════════════════════╝")
        print("="*60)
        
        if self.user_profile.get('name'):
            print(f"\n👋 Welcome back, {self.user_profile['name']}!")
        else:
            print("\n👋 Hello! I'm GeminiAssist, your personal AI assistant.")
        
        print("\nI'm powered by Google Gemini and can help you with:")
        print("  • Answering questions  • Writing code  • Creative tasks")
        print("  • Problem solving      • Research     • And much more!")
        print("\nType 'help' for commands or just start chatting!")
        print("Type 'exit' to quit.\n")
        print("="*60 + "\n")
        
        # Main conversation loop
        while self.running:
            try:
                # Get user input
                user_name = self.user_profile.get('name', 'You')
                user_input = input(f"\n{user_name}: ").strip()
                
                if not user_input:
                    continue
                
                # Check for special commands
                cmd_response = self.process_command(user_input)
                if cmd_response:
                    print(f"\nGeminiAssist: {cmd_response}")
                    if not self.running:
                        break
                    continue
                
                # Check if it's a file creation request
                lower_input = user_input.lower()
                if any(keyword in lower_input for keyword in ['create file', 'create a file', 'make file', 'make a file', 'new file']):
                    print("\n🤔 Processing file creation...", end='\r')
                    file_response = self.process_file_creation_request(user_input)
                    if file_response:
                        print(" " * 40, end='\r')
                        print(f"\nGeminiAssist: {file_response}\n")
                        
                        # Save to history
                        self.conversation_history.append({
                            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            'role': 'user',
                            'content': user_input
                        })
                        self.conversation_history.append({
                            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            'role': 'assistant',
                            'content': file_response
                        })
                        continue
                
                # Show thinking indicator
                print("\n🤔 Thinking...", end='\r')
                
                # Get response from Gemini
                response = self.get_gemini_response(user_input)
                
                # Clear thinking indicator
                print(" " * 20, end='\r')
                
                # Display response
                print(f"GeminiAssist: {response}\n")
                
                # Save to conversation history
                self.conversation_history.append({
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'role': 'user',
                    'content': user_input
                })
                self.conversation_history.append({
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'role': 'assistant',
                    'content': response
                })
                
                # Periodically save memory
                if len(self.conversation_history) % 10 == 0:
                    self.save_memory()
                
            except KeyboardInterrupt:
                print("\n\n⚠️  Interrupted. Type 'exit' to quit properly.")
                continue
            
            except EOFError:
                print("\n")
                break
            
            except Exception as e:
                print(f"\n❌ Error: {str(e)}")
                continue
        
        # Save before exit
        self.save_memory()
        
        print("\n" + "="*60)
        print("Thank you for using GeminiAssist! 🚀")
        print("Your conversation has been saved.")
        print("="*60 + "\n")


def main():
    """Entry point for the assistant"""
    print("\n🚀 Starting GeminiAssist...\n")
    
    # Get API key from environment or user input
    api_key = os.environ.get('GEMINI_API_KEY')
    
    # Create and run assistant
    assistant = GeminiAssistant(api_key=api_key)
    assistant.run()


if __name__ == "__main__":
    main()
