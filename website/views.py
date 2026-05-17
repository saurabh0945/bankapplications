from django.shortcuts import render, redirect
from django.db.models import Q
from django.db import transaction
from decimal import Decimal
import logging
import random
import string
from decimal import Decimal, InvalidOperation
from .models import Customer, CustomUser, Transaction, Transfer, TransactionType, FlowDirection
from django.contrib.auth.hashers import make_password, check_password
from django.db import IntegrityError
from django.contrib import messages
from .forms import TransferForm, CustomUserUpdateForm
from django.core.mail import send_mail
from django.utils.timezone import now

logger = logging.getLogger(__name__)

def home(req):
    return render(req, "home.html")

def Register(req):
    return render(req, "Register.html")

def create_account(req):
    if req.method == "POST":

        # Check email already exists
        email = req.POST['customer_email']
        if Customer.objects.filter(customer_email=email).exists():
            return render(req, "Register.html", {
                "error": "⚠️ This email is already used. Please try another email."
            })

        customer = Customer(
            customer_name=req.POST['customer_name'],
            customer_mobile=req.POST['customer_mobile'],
            customer_email=email,
            customer_password=req.POST['customer_password'],
            customer_images=req.FILES.get('customer_images')
        )

        customer.save()
        return redirect("/")
    
    return render(req, "Register.html")


def Dashboard(req):

    total_users = CustomUser.objects.count()

    user_name = req.session.get("customer_name", "Guest")
    user_image = req.session.get("customer_image", None)

    return render(req, "Dashboard.html", {
        "user_name": user_name,
        "user_image": user_image,
        "total_users": total_users
    })

def login(req):
    return render(req, "login.html")

def login_process(req):
    customer = Customer.objects.filter(
        customer_mobile=req.POST['customer_mobile'],
        customer_password=req.POST['customer_password']
    ).values()

    customer = list(customer)

    if len(customer) == 0:
        return render(req, "login.html")
    else:
        req.session['customer_id'] = customer[0]['id']
        req.session['customer_name'] = customer[0]['customer_name']
        req.session['customer_email'] = customer[0]['customer_email']
        req.session['customer_password'] = customer[0]['customer_password']
        return redirect("/Dashboard")


def bank_informations(req):
    return render(req, "bank_informations.html")

def generate_account_number():
    return ''.join(random.choices("0123456789", k=12))

def generate_password(first_name, phone):
    last_four_digits = phone[-4:] if len(phone) >= 4 else phone
    return first_name + last_four_digits

def generate_ifsc(branch):
    bank_code = "BANK"  
    branch_code = "".join(random.choices(string.digits, k=7))  
    return f"{bank_code}{branch_code}"

def generate_security_pin():
    return str(random.randint(100000, 999999))

def save_bank_info(req):
    if req.method == "POST":
        try:
            account_number = generate_account_number()
            first_name = req.POST['first_name']
            last_name = req.POST['last_name']
            phone = req.POST['phone']
            pan = req.POST['pan']
            aadhaar = req.POST['aadhaar']
            email = req.POST['email']
            branch = req.POST['branch']

            password = generate_password(first_name, phone)
            ifsc_code = generate_ifsc(branch)
            security_pin = generate_security_pin()

            # Duplicate check
            if CustomUser.objects.filter(pan=pan).exists():
                return render(req, "bank_informations.html", {
                    "error": "⚠️ PAN number already exists."
                })

            if CustomUser.objects.filter(aadhaar=aadhaar).exists():
                return render(req, "bank_informations.html", {
                    "error": "⚠️ Aadhaar number already exists."
                })

            # Save data into database
            CustomUser.objects.create(
            branch=branch,
            first_name=first_name,
            last_name=last_name,
            email=email,
            street=req.POST['street'],
            city=req.POST['city'],
            state=req.POST['state'],
            account_type=req.POST['account_type'],
            category=req.POST['category'],
            country=req.POST['country'],
            phone=phone,
            aadhaar=aadhaar,
            pan=pan,
            account_number=account_number,
            ifsc_code=ifsc_code,
            password=password,
            temporary_password=password,
            security_pin=security_pin
            )

            message=f"""
            Hello {first_name} {last_name},
            Your bank account has been created successfully.
            Account Number : {account_number}
            IFSC Code : {ifsc_code}
            Login Password : {password}
            Security PIN : {security_pin}
            Thank You,
            Krushna Banking
            """

            # Show account details on screen
            return render(req, "account_success.html", {
                "first_name": first_name,
                "last_name": last_name,
                "account_number": account_number,
                "ifsc_code": ifsc_code,
                "password": password,
                "security_pin": security_pin,
            })

        except IntegrityError:
            return render(req, "bank_informations.html", {
                "error": "⚠️ User already exists."
            })

    return render(req, "bank_informations.html", {
        "error": "❌ Invalid request."
    })

    
def bank_login(req):
    return render(req, "bank_login.html")

def bank_login_process(req):
    if req.method == "POST":
        account_number = req.POST["account_number"]
        password = req.POST["password"]

        user = CustomUser.objects.filter(account_number=account_number).first()

        if user and password == user.password:
            req.session["user_id"] = user.id
            return redirect("/bank_details/")
        else:
            return render(req, "bank_login.html", {"error": "Invalid credentials. Try again!"})

    return redirect("/bank_login/")

def bank_details(req):
    user_id = req.session.get("user_id")
    if not user_id:
        return redirect("/bank_login/")

    user = CustomUser.objects.get(id=user_id)
    return render(req, "bank.html", {"user": user})

def user_profile(request):
    return render(request, "user_profile.html")

def profile_view(request):

    user_id = request.session.get("user_id") 
    if not user_id:
        return redirect("/bank_login/") 

    try:
        profile = CustomUser.objects.get(id=user_id) 
    except CustomUser.DoesNotExist:
        return redirect("/bank_login/")  

    print("User Data:", profile.__dict__)  

    return render(request, "profile.html", {"profile": profile})
    
def update_profile(request):
    user_id = request.session.get("user_id") 
    if not user_id:
        return redirect("/bank_login/")  

    try:
        user = CustomUser.objects.get(id=user_id)  
    except CustomUser.DoesNotExist:
        return redirect("/bank_login/")  

    if request.method == 'POST':
        form = CustomUserUpdateForm(request.POST, instance=user)
        if form.is_valid():
            user = form.save(commit=False)

            if form.cleaned_data["password"]:
                user.password = make_password(form.cleaned_data["password"])

            user.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('/profile_view/')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomUserUpdateForm(instance=user)

    return render(request, 'update_profile.html', {'form': form})


def view_balance(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("/bank_login/")

    try:
        user = CustomUser.objects.get(id=user_id)
    except CustomUser.DoesNotExist:
        return redirect('/bank_details/')

    if request.method == "POST":
        try:
            amount = request.POST.get("amount")
            entered_pin = request.POST.get("security_pin")

            if not amount or not entered_pin:
                messages.error(request, "Please enter an amount and security PIN.")
                return redirect("/view_balance/")

            if entered_pin != user.security_pin:
                messages.error(request, "Incorrect PIN! Transaction denied.")
                return redirect("/view_balance/")

            amount = Decimal(amount)

            if amount <= 0:
                messages.error(request, "Amount must be greater than zero.")
                return redirect("/view_balance/")

            previous_balance = user.balance
            user.balance += amount
            user.save()

            # Record deposit transaction
            Transaction.objects.create(
                user=user,
                amount=amount,
                transaction_type=TransactionType.DEPOSIT,
                previous_balance=previous_balance,
                available_balance=user.balance
            )

            messages.success(request, f"₹{amount} added successfully! New balance: ₹{user.balance}")

        except (ValueError, InvalidOperation):
            messages.error(request, "Invalid amount entered.")
            return redirect("/view_balance/")

    return render(request, "view_balance.html", {"user": user})

def withdraw_money(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("/bank_login/")

    try:
        user = CustomUser.objects.get(id=user_id)
    except CustomUser.DoesNotExist:
        return redirect('/bank_details/')

    if request.method == "POST":
        try:
            amount = request.POST.get("amount")
            entered_pin = request.POST.get("security_pin")

            if not amount or not entered_pin:
                messages.error(request, "Please enter an amount and security PIN.")
                return redirect("/view_balance/")

            if entered_pin != user.security_pin:
                messages.error(request, "Incorrect PIN! Transaction denied.")
                return redirect("/view_balance/")

            amount = Decimal(amount)

            if amount <= 0:
                messages.error(request, "Amount must be greater than zero.")
                return redirect("/view_balance/")

            if user.balance < amount:
                messages.error(request, "Insufficient balance!")
                return redirect("/view_balance/")

            previous_balance = user.balance
            user.balance -= amount
            user.save()

            # Record withdrawal transaction
            Transaction.objects.create(
                user=user,
                amount=amount,
                transaction_type=TransactionType.WITHDRAWAL,
                previous_balance=previous_balance,
                available_balance=user.balance
            )

            messages.success(request, f"₹{amount} withdrawn successfully! New balance: ₹{user.balance}")

        except (ValueError, InvalidOperation):
            messages.error(request, "Invalid amount entered.")
            return redirect("/view_balance/")

    return redirect("/view_balance/")

def verify_pin(request):
    if request.method == "POST":
        user = request.user
        entered_pin = request.POST.get("security_pin")

        if user.security_pin == entered_pin:  # Compare stored PIN
            return JsonResponse({"status": "success", "message": "PIN verified!"})
        else:
            return JsonResponse({"status": "error", "message": "Incorrect PIN!"})

    return JsonResponse({"status": "error", "message": "Invalid request"})


def transfer_money(request):
    """Handles money transfers between users."""
    
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("/bank_login/")

    try:
        from_user = CustomUser.objects.get(id=user_id)
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found!")
        return redirect("/bank_details/")

    if request.method == "POST":
        receiver_acc = request.POST.get("receiver_acc")
        receiver_ifsc = request.POST.get("ifsc_code")
        amount = request.POST.get("amount")

        try:
            amount = Decimal(amount)
            if amount <= 0:
                messages.error(request, "Invalid amount!")
                return redirect("/transfer_money/")
        except (ValueError, TypeError, Decimal.InvalidOperation):
            messages.error(request, "Enter a valid numeric amount!")
            return redirect("/transfer_money/")

        try:
            to_user = CustomUser.objects.get(account_number=receiver_acc, ifsc_code=receiver_ifsc)
        except CustomUser.DoesNotExist:
            messages.error(request, "Receiver account not found!")
            return redirect("/transfer_money/")

        if from_user == to_user:
            messages.error(request, "You cannot transfer money to yourself!")
            return redirect("/transfer_money/")

        if from_user.balance < amount:
            messages.error(request, "Insufficient balance!")
            return redirect("/transfer_money/")

        with transaction.atomic():
            previous_balance_sender = from_user.balance
            from_user.balance -= amount
            from_user.save()

            previous_balance_receiver = to_user.balance
            to_user.balance += amount
            to_user.save()

            transfer_record = Transfer.objects.create(
                from_user=from_user, 
                to_user=to_user,
                amount=amount,
                flow_direction=FlowDirection.OUTGOING,
                transfer_date=now()
            )

            Transaction.objects.create(
                user=from_user,
                amount=amount,
                transaction_type=TransactionType.TRANSFER,
                previous_balance=previous_balance_sender,
                available_balance=from_user.balance,
                transfer=transfer_record 
            )

            Transaction.objects.create(
                user=to_user,
                amount=amount,
                transaction_type=TransactionType.TRANSFER,
                previous_balance=previous_balance_receiver,
                available_balance=to_user.balance,
                transfer=transfer_record 
            )

        messages.success(request, f"₹{amount} successfully transferred to {to_user.first_name}!")
        return redirect("/transfer_money/")

    return render(request, "transfer_money.html")

def all_transactions(request):
    """Displays all transactions for the logged-in user."""
    
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("/bank_login/")

    try:
        user = CustomUser.objects.get(id=user_id)
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found!")
        return redirect("/bank_details/")

    transaction_list = []

    transactions = Transaction.objects.filter(user=user).order_by("-created_at")

    for txn in transactions:
        transfer = txn.transfer  

        if transfer:
            if transfer.from_user == user:
                flow = "Outgoing"
                receiver = transfer.to_user.first_name if transfer.to_user else "Unknown"
            else:
                flow = "Incoming"
                receiver = transfer.from_user.first_name if transfer.from_user else "Unknown"
        else:
            if txn.transaction_type == TransactionType.DEPOSIT:
                flow = "N/A"
                receiver = "Bank"
            elif txn.transaction_type == TransactionType.WITHDRAWAL:
                flow = "N/A"
                receiver = "ATM/Bank"
            else:
                flow = "N/A"
                receiver = "Unknown"

        transaction_list.append({
            "date": txn.created_at.strftime("%B %d, %Y"),
            "transaction_type": txn.get_transaction_type_display(), 
            "flow": flow,
            "sender": transfer.from_user.first_name if transfer else "N/A",  # ✅ Added sender column
            "receiver": transfer.to_user.first_name if transfer else "N/A",
            "amount": f"{txn.amount:.2f}",
            "previous_balance": f"{txn.previous_balance:.2f}",
            "available_balance": f"{txn.available_balance:.2f}",
        })

    transaction_list.sort(key=lambda x: x["date"], reverse=True)

    context = {"transactions": transaction_list}
    return render(request, "all_transactions.html", context)

def clear_transactions(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("/bank_login/")

    try:
        user = CustomUser.objects.get(id=user_id)
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found!")
        return redirect("/bank_details/")

    Transaction.objects.filter(user=user).delete()
    Transfer.objects.filter(Q(from_user=user) | Q(to_user=user)).delete()

    messages.success(request, "All transactions have been cleared.")
    return redirect("all_transactions")


def dashboard_logout(req):
    req.session.flush()
    return redirect("/")

def acc_logout(req):
    req.session.flush()
    return redirect("/bank_login/")

from django.shortcuts import render
from django.http import JsonResponse
from .models import BankingMessage

def Messages(request):
    if not request.user.is_authenticated:
        return render(request, 'Messages.html', {'messages': []})  
    
    user = request.user
    messages = BankingMessage.objects.filter(user=user).order_by('-date')[:5]  
    return render(request, 'Messages.html', {'messages': messages})

def get_messages(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'User is not authenticated'}, status=401)

    user = request.user
    messages = BankingMessage.objects.filter(user=user).order_by('-date')[:5]  
    message_list = [{"date": msg.date.strftime("%Y-%m-%d %H:%M"), "content": msg.content} for msg in messages]
    return JsonResponse(message_list, safe=False)

from django.shortcuts import render

def custom_404_view(request, exception):
    return render(request, '404.html', status=404)
