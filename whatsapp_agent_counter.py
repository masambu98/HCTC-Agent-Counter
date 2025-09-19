#!/usr/bin/env python3
"""
WhatsApp Agent Message Counter
Type messages with ^INITIALS and press ENTER to count
"""

import keyboard
import time
import pyautogui
import pyperclip
import win32gui
from datetime import datetime
import pandas as pd
import os
import re
from difflib import get_close_matches
import threading
from pynput import mouse
import queue
import json
from pathlib import Path

class WhatsAppAgentCounter:
    def __init__(self):
        # Counter file to communicate with UI
        self.counter_file = Path(os.path.expanduser('~')) / 'hctc_counter.json'
        self.total_messages = 0
        self.load_counter()
        # Will match any 2-4 uppercase letters after ^ at the end of the message
        self.initials_pattern = re.compile(r'\^([A-Z]{2,4})\s*$')
        self.agent_initials = set()  # Will store unique initials as they're found
        self.daily_counts = {}
        self.current_message = ""
        self.current_contact = "Unknown"
        self.current_platform = "Unknown"
        self.report_folder = "agent_reports"
        
        # Message tracking
        self.pending_message = ""
        self.running = True
        self.last_send_time = 0
        self.send_cooldown = 1.0  # 1 second cooldown between sends
        
        # Enhanced platform detection patterns
        self.platform_patterns = {
            'WhatsApp': [
                'whatsapp',  # General WhatsApp
                'web.whatsapp.com',  # Web WhatsApp
                ' - whatsapp',  # App with title format
                'whatsapp web'  # WhatsApp Web
            ],
            'X': [
                'twitter',  # Old Twitter
                'x.com',  # New X domain
                ' / ',  # Common in web titles
                'on x:',  # Common in notifications
                'posting on x',
                'tweet',
                'x (twitter)'
            ],
            'Facebook': [
                'facebook',  # General Facebook
                'messenger',  # Messenger
                'facebook messenger',
                'fb.com',
                'facebook.com',
                ' - facebook',  # Common in browser tabs
                'messenger.com',
                ' - messenger',
                'fb messenger',
                'facebook chat',
                'fb chat',
                'fb message'
            ],
            # Keep other platforms but with lower priority
            'Gmail': ['gmail'],
            'Instagram': ['instagram'],
            'LinkedIn': ['linkedin']
        }
        
        # Create reports folder
        os.makedirs(self.report_folder, exist_ok=True)
        
        # Initialize today's counts (no initial agents, will be added dynamically)
        today = datetime.now().strftime('%Y-%m-%d')
        self.daily_counts[today] = {}
        
        # Single report file path
        self.report_file = os.path.join(self.report_folder, "agent_report.xlsx")
        
        # Set up pyautogui
        pyautogui.FAILSAFE = False
        pyautogui.PAUSE = 0.1
        
        # Initialize clipboard monitoring
        self.last_clipboard_content = pyperclip.paste()
        
    def on_key_press(self, event):
        # Check for Enter key to process message
        if event.name == 'enter':
            # Only process if we have a message with initials and it's not a duplicate send
            current_time = time.time()
            if '^' in self.current_message and (current_time - self.last_send_time) > self.send_cooldown:
                self.last_send_time = current_time
                self.detect_platform()
                self.get_contact_name()
                self.process_message()
            self.current_message = ""
        # Check for Escape key to exit
        elif event.name == 'esc':
            print("\nSaving and exiting...")
            self.save_report()
            return False
        # Handle backspace
        elif event.name == 'backspace':
            if self.current_message:
                self.current_message = self.current_message[:-1]
        # Add to current message (only alphanumeric and special characters)
        elif len(event.name) == 1 and event.name.isprintable() and event.name not in ['\r', '\n']:
            self.current_message += event.name
            # Store as pending message for mouse click detection
            self.pending_message = self.current_message
            # Only show the last few characters to avoid clutter
            preview = self.current_message[-20:]
            if len(self.current_message) > 20:
                preview = '...' + preview
            print(f"\rMessage: {preview}", end='', flush=True)
    
    def get_contact_name(self):
        """Extract contact name from the browser window title"""
        try:
            # Get the active window title
            window = win32gui.GetForegroundWindow()
            window_title = win32gui.GetWindowText(window)
            
            # Check if this is a Twitter/X window first
            if any(p in window_title.lower() for p in ['twitter', 'x.com', ' / ']):
                self.current_platform = 'X'  # Set platform to X for Twitter
                # Extract just the contact name (part before the first slash)
                contact = window_title.split(' / ')[0].strip()
                # Clean up any browser names
                for suffix in [' - Google Chrome', ' - Microsoft​ Edge', ' - Brave', ' - Mozilla Firefox']:
                    contact = contact.replace(suffix, '').strip()
                self.current_contact = contact
                print(f"\n📱 Current contact: {self.current_contact} (on {self.current_platform})")
                return self.current_contact
            
            # For Facebook/Messenger - special handling for profile names with numbers
            if 'messenger' in window_title.lower() or 'facebook' in window_title.lower():
                self.current_platform = 'Facebook'
                # Try to extract the contact name before the first separator
                for sep in [' | ', ' - ']:
                    if sep in window_title:
                        contact = window_title.split(sep)[0].strip()
                        # Clean up any browser names
                        for suffix in [' - Google Chrome', ' - Microsoft​ Edge', ' - Brave', ' - Mozilla Firefox']:
                            contact = contact.replace(suffix, '').strip()
                        if contact and len(contact) > 2 and not contact.isdigit():
                            self.current_contact = contact
                            print(f"\n📱 Current contact: {self.current_contact} (on {self.current_platform})")
                            return self.current_contact
            
            # For other platforms
            patterns = [
                ('WhatsApp', ' - '),  # WhatsApp Web
                ('Gmail', ' - '),     # Gmail
                ('Instagram', ' • '),  # Instagram
                ('LinkedIn', ' | ')    # LinkedIn
            ]
            
            # Try to extract contact name based on platform
            for platform, sep in patterns:
                if platform.lower() in window_title.lower():
                    contact = window_title.split(sep)[0].strip()
                    # Clean up any browser names
                    for suffix in [' - Google Chrome', ' - Microsoft​ Edge', ' - Brave', ' - Mozilla Firefox']:
                        contact = contact.replace(suffix, '').strip()
                    if contact and len(contact) > 2:
                        self.current_contact = contact
                        self.current_platform = platform
                        print(f"\n📱 Current contact: {self.current_contact} (on {self.current_platform})")
                        return self.current_contact
            
            # If no pattern matched, use the window title but clean it up
            if window_title and len(window_title) > 2:
                # Clean up the window title (remove browser and other noise)
                clean_title = window_title
                for suffix in [' - Google Chrome', ' - Microsoft​ Edge', ' - Brave', ' - Mozilla Firefox']:
                    clean_title = clean_title.replace(suffix, '').strip()
                self.current_contact = clean_title
                print(f"\n📱 Using window title as contact: {self.current_contact}")
            else:
                self.current_contact = "Unknown"
                
        except Exception as e:
            print(f"\n⚠️ Could not detect contact name: {e}")
            self.current_contact = "Unknown"
        
        return self.current_contact
    
    # Removed monitor_clipboard method as we no longer track clipboard content
    
    # Removed process_clipboard_message as we no longer process clipboard content
    
    def on_mouse_click(self, x, y, button, pressed):
        """Handle mouse clicks - detect Send button clicks"""
        current_time = time.time()
        if pressed and button == mouse.Button.left and (current_time - self.last_send_time) > self.send_cooldown:
            # Check if we have a pending message with initials
            if self.pending_message and '^' in self.pending_message:
                match = self.initials_pattern.search(self.pending_message)
                if match:
                    self.last_send_time = current_time
                    initials = match.group(1)
                    print(f"\n🖱️ Send button clicked: {initials}")
                    
                    # Update platform and contact info
                    self.detect_platform()
                    self.get_contact_name()
                    
                    # Process the pending message
                    self.process_message_from_pending(initials)
                    
                    # Clear pending message
                    self.pending_message = ""
                    return True  # Indicate a send action was processed
        return False
    
    def process_message_from_pending(self, initials):
        """Process a message that was sent via mouse click or Enter key"""
        # Add to our set of known initials
        self.agent_initials.add(initials)
        today = datetime.now().strftime('%Y-%m-%d')
        if today not in self.daily_counts:
            self.daily_counts[today] = {}
        
        # Create a unique key with initials, contact, and platform
        entry_key = f"{initials} ({self.current_contact}) - {self.current_platform}"
        
        if entry_key not in self.daily_counts[today]:
            self.daily_counts[today][entry_key] = {
                'count': 0,
                'initials': initials,
                'contact': self.current_contact,
                'platform': self.current_platform
            }
        
        # Always increment the count for each message sent
        self.daily_counts[today][entry_key]['count'] += 1
        self.total_messages += 1
        self.save_counter()
        
        print(f"\n✅ Message sent: {initials} with {self.current_contact} "
              f"on {self.current_platform} "
              f"(Handled {self.daily_counts[today][entry_key]['count']} messages today)")
        
        # Save the report after each message
        self.save_report()
        
        return True
    
    def detect_platform(self):
        """Detect which platform is currently active with enhanced detection"""
        try:
            # Get the active window title
            window = win32gui.GetForegroundWindow()
            window_title = win32gui.GetWindowText(window).lower()
            
            # Debug: Print window title for troubleshooting
            # print(f"\nDetecting platform for window: {window_title}")
            
            # Check against known platform patterns with priority to major platforms
            platform_scores = {}
            
            # First pass: Check for exact matches with higher priority
            for platform, patterns in self.platform_patterns.items():
                for pattern in patterns:
                    if pattern in window_title:
                        # Score based on pattern position and length
                        score = len(pattern) * 10  # Longer patterns get higher score
                        if window_title.startswith(pattern):
                            score += 20  # Higher score if pattern is at start
                        platform_scores[platform] = max(platform_scores.get(platform, 0), score)
            
            # If we found matches, use the one with highest score
            if platform_scores:
                best_platform = max(platform_scores.items(), key=lambda x: x[1])[0]
                if self.current_platform != best_platform:
                    self.current_platform = best_platform
                    # print(f"Platform detected: {best_platform}")
                return
                
            # If no match found, try to detect based on window class
            try:
                window_class = win32gui.GetClassName(window).lower()
                if 'chrome' in window_class or 'firefox' in window_class or 'edge' in window_class:
                    # Check URL for web-based platforms
                    if 'whatsapp' in window_title:
                        self.current_platform = 'WhatsApp'
                        return
                    elif 'facebook' in window_title or 'messenger' in window_title:
                        self.current_platform = 'Facebook'
                        return
                    elif 'twitter' in window_title or 'x.com' in window_title:
                        self.current_platform = 'X'
                        return
            except:
                pass
                
            # If we still don't have a match, keep the previous platform
            # print(f"No platform detected, keeping: {self.current_platform}")
            
        except Exception as e:
            # Keep the current platform if detection fails
            # print(f"Error detecting platform: {e}")
            pass
            print(f"\n⚠️ Could not detect platform: {e}")
    
    def process_message(self):
        """Process a message that was sent via Enter key"""
        # Skip if message doesn't contain ^INITIALS
        if '^' not in self.current_message:
            return False
            
        # Check if message ends with ^INITIALS
        match = self.initials_pattern.search(self.current_message)
        if match:
            initials = match.group(1)
            print(f"\n↵ Enter key send: {initials}")
            self.process_message_from_pending(initials)
            return True
        return False
    
    def load_counter(self):
        """Load the counter from file"""
        try:
            if self.counter_file.exists():
                with open(self.counter_file, 'r') as f:
                    data = json.load(f)
                    self.total_messages = data.get('count', 0)
        except Exception as e:
            print(f"Error loading counter: {e}")
    
    def save_counter(self):
        """Save the current counter to file"""
        try:
            with open(self.counter_file, 'w') as f:
                json.dump({'count': self.total_messages}, f)
        except Exception as e:
            print(f"Error saving counter: {e}")
    
    def save_report(self, new_data_only=True):
        """Save or update Excel report with new data
        
        Args:
            new_data_only (bool): If True, only save new data. If False, save all data.
        """
        try:
            print("\n💾 Saving report...")
            
            # Prepare new data - KEEP PLATFORMS SEPARATE
            new_entries = []
            today = datetime.now().strftime('%Y-%m-%d')
            
            # Ensure we have today's data
            if today not in self.daily_counts:
                self.daily_counts[today] = {}
            
            # Process each day's data
            for date, entries in self.daily_counts.items():
                # Skip empty days
                if not entries:
                    continue
                    
                # Group entries by platform first
                platform_groups = {}
                for entry_key, data in entries.items():
                    count = data.get('count', 0)
                    if count > 0:
                        platform = data.get('platform', 'Unknown')
                        initials = data.get('initials', 'UNKNOWN')
                        contact = data.get('contact', 'Unknown')
                        
                        # Create a unique key for this agent/platform/contact combination
                        group_key = (initials, platform, contact)
                        
                        if group_key not in platform_groups:
                            platform_groups[group_key] = {
                                'count': 0,
                                'contacts': set()
                            }
                            
                        platform_groups[group_key]['count'] += count
                        platform_groups[group_key]['contacts'].add(contact)
                
                # Create one entry per platform with all contacts
                for (initials, platform, _), group_data in platform_groups.items():
                    contacts = ', '.join(sorted(group_data['contacts']))
                    new_entries.append({
                        'DATE': date,
                        'AGENT': initials,
                        'CONTACT': contacts,
                        'PLATFORM': platform,
                        'DESCRIPTION': f"I handled {group_data['count']} message{'' if group_data['count'] == 1 else 's'} on {platform}",
                        'PHONE_NUMBERS': contacts,
                        'TIMESTAMP': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    })
            
            if not new_entries:
                print("No new data to save in report.")
                return
            
            print(f"Prepared {len(new_entries)} entries for the report")
            new_df = pd.DataFrame(new_entries)
            
            # If report file exists and we're not forcing a full save, load existing data
            if os.path.exists(self.report_file) and new_data_only:
                try:
                    print("Merging with existing report...")
                    # Read existing data
                    with pd.ExcelFile(self.report_file) as xls:
                        if 'Dashboard' in xls.sheet_names:
                            existing_df = pd.read_excel(xls, sheet_name='Dashboard')
                            
                            # Create a set of unique identifiers for existing entries
                            existing_identifiers = set(
                                zip(existing_df['AGENT'], 
                                    existing_df['CONTACT'], 
                                    existing_df['PLATFORM'],
                                    existing_df['DATE'])
                            )
                            
                            # Filter out any new entries that already exist
                            new_entries_filtered = []
                            for entry in new_entries:
                                identifier = (entry['AGENT'], entry['CONTACT'], 
                                            entry['PLATFORM'], entry['DATE'])
                                if identifier not in existing_identifiers:
                                    new_entries_filtered.append(entry)
                            
                            if new_entries_filtered:
                                print(f"Adding {len(new_entries_filtered)} new entries to existing report")
                                combined_df = pd.concat([existing_df, pd.DataFrame(new_entries_filtered)])
                            else:
                                print("No new entries to add, using existing report")
                                combined_df = existing_df
                        else:
                            print("No 'Dashboard' sheet found, creating new report")
                            combined_df = new_df
                except Exception as e:
                    print(f"\n⚠️ Error reading existing report, creating new one: {e}")
                    combined_df = new_df
            else:
                print("Creating new report")
                combined_df = new_df
            
            # Ensure we're using the agent_reports folder
            os.makedirs(self.report_folder, exist_ok=True)
            
            # Create a backup of the existing file if it exists
            if os.path.exists(self.report_file):
                backup_file = os.path.join(self.report_folder, f"agent_report_backup_{int(time.time())}.xlsx")
                import shutil
                shutil.copy2(self.report_file, backup_file)
                print(f"Created backup at: {backup_file}")
            
            # Save to Excel
            print(f"Saving report to: {self.report_file}")
            with pd.ExcelWriter(self.report_file, engine='openpyxl') as writer:
                # Sort by date (newest first) and then by agent name
                combined_df = combined_df.sort_values(by=['DATE', 'AGENT'], ascending=[False, True])
                
                # Save Dashboard with all data
                combined_df.to_excel(writer, sheet_name='Dashboard', index=False)
                
                # Create individual agent sheets with combined contacts
                for agent in combined_df['AGENT'].unique():
                    agent_data = combined_df[combined_df['AGENT'] == agent].copy()
                    
                    # Group by date and platform, combine contacts and descriptions
                    grouped = agent_data.groupby(['DATE', 'PLATFORM']).agg({
                        'CONTACT': lambda x: ', '.join(sorted(set(x))),
                        'DESCRIPTION': 'first',
                        'TIMESTAMP': 'last'
                    }).reset_index()
                    
                    # Reorder columns
                    formatted_data = grouped[['DATE', 'PLATFORM', 'DESCRIPTION', 'CONTACT', 'TIMESTAMP']]
                    
                    # Save to Excel
                    sheet_name = f'Agent_{agent}'
                    formatted_data.to_excel(writer, sheet_name=sheet_name, index=False)
                    
                    # Auto-adjust column widths
                    worksheet = writer.sheets[sheet_name]
                    for idx, col in enumerate(formatted_data.columns):
                        max_length = max(
                            formatted_data[col].astype(str).apply(len).max(),
                            len(str(col))
                        ) + 2  # Add a little extra space
                        worksheet.column_dimensions[chr(65 + idx)].width = min(max_length, 50)
                
                # Create summary sheet
                summary = combined_df.groupby(['AGENT', 'PLATFORM']).size().unstack(fill_value=0)
                summary['TOTAL'] = summary.sum(axis=1)
                summary = summary.sort_values('TOTAL', ascending=False)
                summary.to_excel(writer, sheet_name='Summary')
                
                # Format the Summary sheet
                worksheet = writer.sheets['Summary']
                for idx, col in enumerate(summary.columns):
                    max_length = max(
                        summary[col].astype(str).apply(len).max(),
                        len(str(col))
                    ) + 2
                    worksheet.column_dimensions[chr(65 + idx)].width = min(max_length, 30)
            
            print(f"✅ Report successfully updated: {self.report_file}")
            
        except Exception as e:
            print(f"\n❌ Error saving report: {e}")
            import traceback
            traceback.print_exc()
            
            # If we failed to save, try to restore from backup if it exists
            if 'backup_file' in locals() and os.path.exists(backup_file):
                try:
                    shutil.copy2(backup_file, self.report_file)
                    print(f"Restored previous report from backup: {backup_file}")
                except Exception as restore_error:
                    print(f"Failed to restore from backup: {restore_error}")
                    
        except PermissionError:
            print("\n⚠️ Could not save report (file might be open in Excel)")
            # Try to save with a backup filename
            try:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                backup_file = os.path.join(self.report_folder, f"agent_report_backup_{timestamp}.xlsx")
                print(f"💾 Saving backup report: {backup_file}")
                
                with pd.ExcelWriter(backup_file, engine='openpyxl') as writer:
                    combined_df.to_excel(writer, sheet_name='Dashboard', index=False)
                    
                    # Merge date cells in Dashboard
                    self.merge_date_cells(writer, 'Dashboard', combined_df)
                    
                    # Create individual agent sheets with combined contacts
                    for agent in combined_df['AGENT'].unique():
                        agent_data = combined_df[combined_df['AGENT'] == agent].copy()
                        grouped = agent_data.groupby(['DATE', 'PLATFORM']).agg({
                            'CONTACT': lambda x: ', '.join(sorted(set(x))),
                            'DESCRIPTION': 'first',
                            'TIMESTAMP': 'last'
                        }).reset_index()
                        formatted_data = grouped[['DATE', 'PLATFORM', 'DESCRIPTION', 'CONTACT', 'TIMESTAMP']]
                        sheet_name = f'Agent_{agent}'
                        formatted_data.to_excel(writer, sheet_name=sheet_name, index=False)
                        
                        # Merge date cells in agent sheet
                        self.merge_date_cells(writer, sheet_name, formatted_data)
                    
                    # Create summary sheet
                    summary = combined_df.groupby(['AGENT', 'PLATFORM']).size().unstack(fill_value=0)
                    summary['TOTAL'] = summary.sum(axis=1)
                    summary.to_excel(writer, sheet_name='Summary')
                
                print(f"✅ Backup report saved successfully: {backup_file}")
                
            except Exception as backup_error:
                print(f"❌ Could not save backup report either: {backup_error}")
        except Exception as e:
            print(f"\n⚠️ Error saving report: {e}")
    
    def merge_date_cells(self, writer, sheet_name, df):
        """Merge date cells when they are the same"""
        try:
            from openpyxl.utils import get_column_letter
            
            worksheet = writer.sheets[sheet_name]
            
            # Find consecutive rows with same date
            current_date = None
            start_row = 2  # Start from row 2 (after header)
            merge_count = 0
            
            for idx, row in df.iterrows():
                row_num = idx + 2  # +2 because pandas is 0-indexed and we have header
                
                if current_date is None:
                    current_date = row['DATE']
                    start_row = row_num
                    merge_count = 1
                elif row['DATE'] == current_date:
                    merge_count += 1
                else:
                    # Merge the previous group if more than 1 row
                    if merge_count > 1:
                        end_row = start_row + merge_count - 1
                        worksheet.merge_cells(f'A{start_row}:A{end_row}')
                    
                    # Start new group
                    current_date = row['DATE']
                    start_row = row_num
                    merge_count = 1
            
            # Merge the last group if more than 1 row
            if merge_count > 1:
                end_row = start_row + merge_count - 1
                worksheet.merge_cells(f'A{start_row}:A{end_row}')
                
        except Exception as e:
            print(f"⚠️ Could not merge date cells: {e}")
    
    def start(self):
        print("="*70)
        print("MULTI-PLATFORM AGENT MESSAGE COUNTER")
        print("="*70)
        print(f"\n📂 Report file: {os.path.abspath(self.report_file)}")
        
        print("\nSUPPORTED PLATFORMS:")
        print("- WhatsApp Web")
        print("- Twitter/X")
        print("- Facebook/Messenger")
        print("- Gmail")
        print("- Instagram")
        print("- LinkedIn")
        
        print("\nHOW TO USE:")
        print("1. Open any supported platform in your browser")
        print("2. Click on a conversation")
        print("3. Type your message")
        print("4. End with ^INITIALS (e.g., 'Hello ^AM')")
        print("5. Press ENTER or click Send to count the message")
        print("\nPress ESC to save and exit")
        
        # Start mouse listener
        self.mouse_listener = mouse.Listener(on_click=self.on_mouse_click)
        self.mouse_listener.start()
        
        # Start listening to keyboard
        keyboard.on_press(self.on_key_press)
        
        # Keep the script running
        try:
            while self.running:
                time.sleep(0.1)
        except KeyboardInterrupt:
            pass
        finally:
            self.running = False
            keyboard.unhook_all()
            if self.mouse_listener:
                self.mouse_listener.stop()
            self.save_report()

if __name__ == "__main__":
    # Install required packages if needed
    try:
        import keyboard
        import pandas
        import openpyxl
    except ImportError:
        print("Installing required packages...")
        import subprocess
        import sys
        subprocess.check_call([sys.executable, "-m", "pip", "install", "keyboard", "pandas", "openpyxl"])
        print("\nPlease restart the script after installation completes.")
    else:
        counter = WhatsAppAgentCounter()
        counter.start()
