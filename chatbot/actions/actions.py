from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet
import requests
import json
from datetime import datetime

# Your Spring Boot API base URL
API_BASE = "http://localhost:8080"

def format_amount(amount):
    """Format number as Indian currency"""
    try:
        return f"₹{float(amount):,.2f}"
    except:
        return f"₹{amount}"

def format_datetime(dt_str):
    """Format datetime string to readable format"""
    try:
        dt = datetime.fromisoformat(str(dt_str).replace('Z', '+00:00'))
        return dt.strftime("%d %b %Y, %I:%M %p")
    except:
        return str(dt_str)[:16] if dt_str else "N/A"


class ActionCheckBalance(Action):
    """Calls GET /api/accounts/{accountNumber}/balance"""
    
    def name(self) -> Text:
        return "action_check_balance"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        # Get account number from slot or entity
        account_number = tracker.get_slot("account_number")
        
        if not account_number:
            # Check if mentioned in message
            entities = tracker.latest_message.get("entities", [])
            for entity in entities:
                if entity.get("entity") == "account_number":
                    account_number = entity.get("value")
                    break
        
        if not account_number:
            dispatcher.utter_message(
                text="Please provide your account number.\n\n"
                     "Example: *check balance for CBI001001*\n\n"
                     "(Demo accounts: CBI001001, CBI001002, CBI001003)"
            )
            return []
        
        try:
            # Call your Spring Boot API
            response = requests.get(
                f"{API_BASE}/api/accounts/{account_number}/balance",
                timeout=5
            )
            data = response.json()
            
            if data.get("success"):
                balance_data = data.get("data", {})
                balance = balance_data.get("balance", 0)
                holder = balance_data.get("accountHolder", "Customer")
                acc_no = balance_data.get("accountNumber", account_number)
                
                message = (
                    f"✅ **Balance Enquiry**\n\n"
                    f"👤 Account Holder: {holder}\n"
                    f"🏦 Account Number: {acc_no}\n"
                    f"💰 Available Balance: **{format_amount(balance)}**\n\n"
                    f"_Balance as of {datetime.now().strftime('%d %b %Y, %I:%M %p')}_\n\n"
                    f"Would you like to see your recent transactions?"
                )
                dispatcher.utter_message(text=message)
                return [SlotSet("account_number", account_number)]
            else:
                error_msg = data.get("message", "Account not found")
                dispatcher.utter_message(
                    text=f"❌ {error_msg}\n\n"
                         f"Please check the account number and try again.\n"
                         f"Demo accounts: CBI001001, CBI001002, CBI001003"
                )
        except requests.exceptions.ConnectionError:
            dispatcher.utter_message(
                text="⚠️ Banking system is temporarily unavailable.\n\n"
                     "Please try after a moment or call 1800-22-1911"
            )
        except Exception as e:
            dispatcher.utter_message(
                text=f"❌ Unable to fetch balance. Please try again.\n"
                     f"Error: {str(e)}"
            )
        
        return []


class ActionMiniStatement(Action):
    """Calls GET /api/reports/statement/{accountNumber}"""
    
    def name(self) -> Text:
        return "action_mini_statement"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        account_number = tracker.get_slot("account_number")
        
        if not account_number:
            entities = tracker.latest_message.get("entities", [])
            for entity in entities:
                if entity.get("entity") == "account_number":
                    account_number = entity.get("value")
                    break
        
        if not account_number:
            dispatcher.utter_message(
                text="Which account number would you like the statement for?\n\n"
                     "Example: *statement for CBI001001*"
            )
            return []
        
        try:
            response = requests.get(
                f"{API_BASE}/api/reports/statement/{account_number}",
                timeout=5
            )
            data = response.json()
            
            if data.get("success"):
                stmt_data = data.get("data", {})
                transactions = stmt_data.get("transactions", [])
                holder = stmt_data.get("accountHolder", "Customer")
                balance = stmt_data.get("currentBalance", 0)
                total = stmt_data.get("totalTransactions", 0)
                
                if not transactions:
                    dispatcher.utter_message(
                        text=f"📋 **Mini Statement — {account_number}**\n\n"
                             f"👤 {holder}\n"
                             f"💰 Current Balance: {format_amount(balance)}\n\n"
                             f"No transactions found yet.\n"
                             f"Make a deposit or transfer to see transactions here!"
                    )
                    return [SlotSet("account_number", account_number)]
                
                # Build transaction table
                msg = (
                    f"📋 **Mini Statement — {account_number}**\n"
                    f"👤 {holder} | 💰 Balance: {format_amount(balance)}\n"
                    f"Showing last {len(transactions)} of {total} transactions:\n"
                    f"{'─' * 40}\n"
                )
                
                for i, txn in enumerate(transactions[:5], 1):
                    txn_type = txn.get("type", "")
                    amount = txn.get("amount", 0)
                    remarks = txn.get("remarks", "")[:25]
                    timestamp = format_datetime(txn.get("timestamp"))
                    status = txn.get("status", "")
                    
                    # Credit or debit indicator
                    if txn_type == "DEPOSIT":
                        indicator = "⬆️ CR"
                        amount_str = f"+{format_amount(amount)}"
                    else:
                        indicator = "⬇️ DR"
                        amount_str = f"-{format_amount(amount)}"
                    
                    msg += f"\n{i}. {indicator} {amount_str}\n"
                    msg += f"   {remarks}\n"
                    msg += f"   {timestamp}\n"
                
                msg += f"\n{'─' * 40}\n"
                msg += "💡 Visit internet banking for full statement"
                
                dispatcher.utter_message(text=msg)
                return [SlotSet("account_number", account_number)]
            else:
                error_msg = data.get("message", "Could not fetch statement")
                dispatcher.utter_message(text=f"❌ {error_msg}")
                
        except requests.exceptions.ConnectionError:
            dispatcher.utter_message(
                text="⚠️ Banking system temporarily unavailable.\n"
                     "Call 1800-22-1911 for account statement."
            )
        except Exception as e:
            dispatcher.utter_message(text=f"❌ Error fetching statement: {str(e)}")
        
        return []


class ActionGetAllAccounts(Action):
    """Shows all accounts — demo/admin feature"""
    
    def name(self) -> Text:
        return "action_get_all_accounts"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        try:
            response = requests.get(f"{API_BASE}/api/accounts", timeout=5)
            data = response.json()
            
            if data.get("success"):
                accounts = data.get("data", [])
                
                msg = "🏦 **CBI Banking System — Active Accounts:**\n\n"
                for acc in accounts:
                    msg += (
                        f"• **{acc.get('accountNumber')}** — "
                        f"{acc.get('accountHolderName')} "
                        f"({acc.get('accountType')}) "
                        f"| {format_amount(acc.get('balance', 0))}\n"
                    )
                msg += "\n_Ask me: 'balance for CBI001001' to check any account_"
                dispatcher.utter_message(text=msg)
            else:
                dispatcher.utter_message(text="Could not fetch accounts.")
                
        except Exception as e:
            dispatcher.utter_message(text=f"Error: {str(e)}")
        
        return []