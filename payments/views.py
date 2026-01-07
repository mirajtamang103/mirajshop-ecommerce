from django.shortcuts import render, redirect, get_object_or_404
import requests
import json
from core.models import Order
import uuid
from django.http import JsonResponse
from .models import Transaction
from django.core.mail import send_mail
from decouple import config

KHALTI_SECRET_KEY = config("KHALTI_SECRET_KEY")


# Create your views here.
def initkhalti(request, id):
    data  = Order.objects.get(id = id)
 
    url = "https://dev.khalti.com/api/v2/epayment/initiate/"

    payload = json.dumps({
        "return_url": "http://127.0.0.1:8000/payments/verify/",
        "website_url": "http://127.0.0.1:8000/payments/verify/",
        "amount": int(float(data.total))*100,
        "purchase_order_id": data.id,
        "transaction_id" : str(uuid.uuid4),
        "purchase_order_name": data.total,
        "customer_info": {
        "name": request.user.username,
        "email": request.user.email,
        "phone": request.user.phone
        }
    })
    headers = {
    'Authorization': f"key {KHALTI_SECRET_KEY}",
    'Content-Type': 'application/json',
    }

    response = requests.request("POST", url, headers=headers, data=payload)

    print(response.text)
    payment_url = json.loads(response.text)['payment_url']
    return redirect(payment_url)
    # {"pidx":"h3VBgek3cLR64XGRTUvp2M","payment_url":"https://test-pay.khalti.com/?pidx=h3VBgek3cLR64XGRTUvp2M",
    #  "expires_at":"2025-09-02T12:23:14.878625+05:45","expires_in":1800}

def verifyKhalti(request):
    url = "https://a.khalti.com/api/v2/epayment/lookup/"
    if request.method == 'GET':
        headers = {
            'Authorization': f"key {KHALTI_SECRET_KEY}",
            'Content-Type': 'application/json',
        }
        pidx = request.GET.get('pidx')
        transaction_id = request.GET.get('transaction_id')
        purchase_order_id = request.GET.get('purchase_order_id')
        data = json.dumps({
            'pidx':pidx
        })
        res = requests.request('POST',url,headers=headers,data=data)
        print(res)
        print(res.text)

        new_res = json.loads(res.text)
        print(new_res)
        if new_res['status'] == 'Completed':
            order = get_object_or_404(Order, id = purchase_order_id)
            order.is_pay = True
            order.save()

            Transaction.objects.create(order = order, user = request.user, transaction_id = transaction_id, total = new_res['total_amount'])

            # Email
            subject = "Order Confirmation -- Your Payment is success"
            message = f"""
                      Dear {request.user.username}
                      
                      subject : Payments summary

                      Order Summary
                      -------------------------------
                      -------------------------------
                      Order Id      : {transaction_id}
                      Order Name    : {order.product}
                      Amount        : Rs. {order.total}

                      

                      """ 
            from_email = "tamangmiraj@gmail.com"
            recipient_list =[request.user.email]
            send_mail(subject, message, from_email, recipient_list, fail_silently = False)


            return redirect('my_order')
        
       

    else:
        return JsonResponse({'error': 'Invalid request method'}, status=400)