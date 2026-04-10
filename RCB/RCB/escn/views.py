from django.shortcuts import render , redirect
from .forms import RegisterationForm
from .models import Accounts
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages
from .utils.send_otp import otp

# Create your views here.
def index(request):
    return render(request,'index.html')

def register(request):
    form = RegisterationForm()
    if request.method == "POST":
        form = RegisterationForm(request.POST,request.FILES)
        if form.is_valid():
            phone = form.cleaned_data['phone']
            form.save()
            data = Accounts.objects.get(phone = phone)
            send_mail("Thanks for Creating Account In Our bank",f"Your Account Number is {data.acc_number}\n Thank You \n regards \n Manager \n Srimathi",settings.EMAIL_HOST_USER,[data.email],fail_silently=True)
            return redirect("home")
    context = {
        'form' : form
    }
    return render(request,'register.html',context)
def pin_gen(request):
    data = None
    if request.method == "POST":
        acc = int(request.POST.get('acc'))
        phone = int(request.POST.get('phone'))
        aadhar = request.POST.get('aadhar')
        try:
            data = Accounts.objects.get(aadhar = aadhar)
        except:
            messages.error(request,'AAdhar Number is invalid','pin.html')
        if data:
            if data.acc_number == acc:
                if data.phone == phone:
                    one_time_password = otp()
                    request.session['otp'] = one_time_password
                    request.session['acc'] = data.acc_number
                    send_mail("One Time Password",f"Your One Time password is {one_time_password} \n please don't share with anyone \n Thank You",settings.EMAIL_HOST_USER,[data.email],fail_silently=True)
                    return redirect("validate")
                else:
                    messages.error(request,'please the registered Phone number ','pin.html')
            else:
                messages.error(request,'please the check Your Account number ','pin.html')
    return render(request,'pin.html')


def validate(request):
    if request.method == "POST":
        otp = int(request.session['otp'])
        acc = int(request.session['acc'])
        opt = int(request.POST.get('opt'))
        pin = int(request.POST.get('pin'))
        c_pin = int(request.POST.get('c_pin'))
        # print (otp, opt, acc, pin, c_pin)
        if otp == opt:
            if pin == c_pin:
                data = Accounts.objects.get(acc_number = acc)
                data.set_pin(str(pin))
                data.save()
                return redirect("home")
            else:
                messages.error(request,"PIN missmatch",'validaate.html')
        else:
            messages.error(request,"OTP missmatch",'validate.html')
    return render(request,'validate.html')