import json
import datetime
from typing import Dict, List, Optional

class Account:
    def __init__(self, account_number: str, owner_name: str, initial_balance: float = 0.0):
        self.account_number = account_number
        self.owner_name = owner_name
        self.balance = initial_balance
        self.transaction_history = []
        self.created_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def deposit(self, amount: float) -> bool:
        if amount > 0:
            self.balance += amount
            self.transaction_history.append({
                'type': 'DEPOSIT',
                'amount': amount,
                'date': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'balance': self.balance
            })
            return True
        return False
    
    def withdraw(self, amount: float) -> bool:
        if amount > 0 and amount <= self.balance:
            self.balance -= amount
            self.transaction_history.append({
                'type': 'WITHDRAWAL',
                'amount': -amount,
                'date': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'balance': self.balance
            })
            return True
        return False
    
    def get_balance(self) -> float:
        return self.balance
    
    def transfer(self, to_account: 'Account', amount: float) -> bool:
        if self.withdraw(amount):
            to_account.deposit(amount)
            return True
        return False
    
    def to_dict(self) -> Dict:
        return {
            'account_number': self.account_number,
            'owner_name': self.owner_name,
            'balance': self.balance,
            'transaction_history': self.transaction_history,
            'created_date': self.created_date
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        account = cls(data['account_number'], data['owner_name'], data.get('balance', 0.0))
        account.transaction_history = data.get('transaction_history', [])
        account.created_date = data.get('created_date', '')
        return account

class Bank:
    def __init__(self, name: str):
        self.name = name
        self.accounts: Dict[str, Account] = {}
        self.next_account_number = 1000001
        self.load_data()
    
    def create_account(self, owner_name: str, initial_deposit: float = 0.0) -> str:
        account_number = f"ACC{self.next_account_number:07d}"
        account = Account(account_number, owner_name, initial_deposit)
        self.accounts[account_number] = account
        self.next_account_number += 1
        self.save_data()
        return account_number
    
    def get_account(self, account_number: str) -> Optional[Account]:
        return self.accounts.get(account_number)
    
    def list_accounts(self) -> List[Dict]:
        return [{'number': acc.account_number, 'owner': acc.owner_name, 
                'balance': acc.balance} for acc in self.accounts.values()]
    
    def save_data(self):
        try:
            data = {
                'name': self.name,
                'next_account_number': self.next_account_number,
                'accounts': {acc_num: account.to_dict() for acc_num, account in self.accounts.items()}
            }
            with open('bank_data.json', 'w') as f:
                json.dump(data, f, indent=2)
        except:
            pass  # Ignore save errors
    
    def load_data(self):
        try:
            with open('bank_data.json', 'r') as f:
                data = json.load(f)
                self.name = data.get('name', 'Global Bank')
                self.next_account_number = data.get('next_account_number', 1000001)
                self.accounts = {}
                for acc_num, acc_data in data.get('accounts', {}).items():
                    try:
                        self.accounts[acc_num] = Account.from_dict(acc_data)
                    except:
                        pass  # Skip corrupted accounts
        except:
            pass  # No data file yet

class BankManagementSystem:
    def __init__(self):
        self.bank = Bank("Global Bank")
        self.current_account = None
    
    def get_float_input(self, prompt: str) -> float:
        """Safe float input that won't crash"""
        while True:
            try:
                return float(input(prompt))
            except ValueError:
                print("❌ Enter a valid number (like 100.50)")
    
    def get_string_input(self, prompt: str) -> str:
        """Safe string input"""
        return input(prompt).strip()
    
    def display_menu(self):
        print("\n" + "="*60)
        print("🏦 BANK MANAGEMENT SYSTEM")
        print("="*60)
        if self.current_account:
            print(f"👤 {self.current_account.owner_name}")
            print(f"💰 {self.current_account.account_number} | Balance: ${self.current_account.balance:,.2f}")
            print("\n1️⃣  💵 DEPOSIT     2️⃣  💸 WITHDRAW")
            print("3️⃣  🔄 TRANSFER   4️⃣  📋 HISTORY")
            print("5️⃣  👤 INFO       6️⃣  🚪 LOGOUT")
        else:
            print("\n1️⃣  ➕ NEW ACCOUNT  2️⃣  🔐 LOGIN")
            print("3️⃣  📋 ALL ACCOUNTS 4️⃣  ❌ EXIT")
        print("="*60)
    
    def create_account(self):
        print("\n📝 CREATE ACCOUNT")
        name = self.get_string_input("👤 Name: ")
        if not name:
            print("❌ Name required!")
            return
        
        amount = self.get_float_input("💰 Initial Deposit ($0 OK): ")
        account_number = self.bank.create_account(name, max(0, amount))
        print(f"\n✅ SUCCESS!")
        print(f"📱 Account: {account_number}")
        print(f"💰 Balance: ${self.bank.get_account(account_number).get_balance():,.2f}")
        input("\n⏸️  Press Enter to continue...")
    
    def login(self):
        print("\n🔐 LOGIN")
        account_number = self.get_string_input("📱 Account Number: ")
        account = self.bank.get_account(account_number)
        if account:
            self.current_account = account
            print(f"✅ Welcome, {account.owner_name}!")
        else:
            print("❌ Account not found!")
        input("\n⏸️  Press Enter to continue...")
    
    def deposit(self):
        print(f"\n💰 Current Balance: ${self.current_account.balance:,.2f}")
        amount = self.get_float_input("💵 Deposit Amount: ")
        if self.current_account.deposit(amount):
            print(f"✅ Deposited ${amount:,.2f}")
            print(f"💰 New Balance: ${self.current_account.balance:,.2f}")
        else:
            print("❌ Invalid amount!")
        input("\n⏸️  Press Enter...")
    
    def withdraw(self):
        print(f"\n💰 Current Balance: ${self.current_account.balance:,.2f}")
        amount = self.get_float_input("💸 Withdraw Amount: ")
        if self.current_account.withdraw(amount):
            print(f"✅ Withdrew ${amount:,.2f}")
            print(f"💰 New Balance: ${self.current_account.balance:,.2f}")
        else:
            print("❌ Insufficient funds!")
        input("\n⏸️  Press Enter...")
    
    def show_history(self):
        print("\n📋 LAST 10 TRANSACTIONS")
        print("-" * 60)
        print(f"{'Date':<18} {'Type':<12} {'Amount':<10} {'Balance'}")
        print("-" * 60)
        for txn in self.current_account.transaction_history[-10:]:
            date = txn['date'][:16]
            amount = f"${txn['amount']:.2f}"
            balance = f"${txn['balance']:.2f}"
            print(f"{date:<18} {txn['type']:<12} {amount:<10} {balance}")
        input("\n⏸️  Press Enter...")
    
    def show_info(self):
        print("\n👤 ACCOUNT INFO")
        print("-" * 40)
        print(f"Name: {self.current_account.owner_name}")
        print(f"Number: {self.current_account.account_number}")
        print(f"Balance: ${self.current_account.balance:,.2f}")
        print(f"Created: {self.current_account.created_date}")
        print(f"Transactions: {len(self.current_account.transaction_history)}")
        input("\n⏸️  Press Enter...")
    
    def list_accounts(self):
        accounts = self.bank.list_accounts()
        if not accounts:
            print("\n📭 No accounts yet!")
        else:
            print("\n📋 ALL ACCOUNTS")
            print("-" * 50)
            print(f"{'Number':<12} {'Owner':<20} {'Balance'}")
            print("-" * 50)
            for acc in accounts:
                print(f"{acc['number']:<12} {acc['owner']:<20} ${acc['balance']:>10,.2f}")
        input("\n⏸️  Press Enter...")
    
    def run(self):
        print("🔥 BANK SYSTEM STARTED!")
        while True:
            try:
                self.display_menu()
                choice = self.get_string_input("Choose (1-6): ").strip()
                
                if self.current_account:
                    if choice == '1': self.deposit()
                    elif choice == '2': self.withdraw()
                    elif choice == '3': 
                        print("🔄 Transfer not implemented yet!")
                        input("Press Enter...")
                    elif choice == '4': self.show_history()
                    elif choice == '5': self.show_info()
                    elif choice == '6':
                        print("👋 Logout!")
                        self.current_account = None
                    else: print("❌ Invalid!")
                else:
                    if choice == '1': self.create_account()
                    elif choice == '2': self.login()
                    elif choice == '3': self.list_accounts()
                    elif choice == '4':
                        print("👋 Goodbye!")
                        self.bank.save_data()
                        break
                    else: print("❌ Invalid!")
                        
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                self.bank.save_data()
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                input("Press Enter to continue...")

if __name__ == "__main__":
    BankManagementSystem().run()