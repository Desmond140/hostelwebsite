from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Booking, Student, Amenity, Room
from .forms import BookingForm, StudentUpdateForm
from django.contrib.auth.decorators import user_passes_test
import random
import string
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from .forms import ContactForm
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags

@login_required
def book_a_bed(request):
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.student = request.user
            # Logic to calculate final price on backend
            booking.total_price = booking.duration_months * 15000
            booking.save()
            subject="Lux Pod Reservation Received",
            message = f"Hi{request.user.first_name}, \n\nWe've received your request for Room{booking.room.room_number}.Our manager will review it shortly!",
            from_email='concierge@luxpod.com',
            recipient_list=[request.user.email],
            messages.success(request, "Booking request sent and confirmation email dispatched!")
            return redirect('account')
    else:
        form = BookingForm()
        form.fields['room'].queryset = Room.objects.all(is_available=True)
    return render(request, 'book_a_bed.html', {'form': form})

@login_required
def account(request):
    bookings = Booking.objects.filter(student=request.user).order_by('-created_at')
    return render(request, 'account.html', {'bookings': bookings})

def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, student=request.user)
    if booking.status == 'pending':
        booking.delete()
        messages.success(request, "Booking cancelled.")
    return redirect('account')


# Only allow staff members to see this page
@user_passes_test(lambda u: u.is_staff)
def manager_dashboard(request):
    # Fetch all bookings that are still pending
    pending_bookings = Booking.objects.filter(status='pending').order_by('-created_at')
    # Fetch all approved bookings
    approved_bookings = Booking.objects.filter(status='approved').order_by('-created_at')

    context = {
        'pending': pending_bookings,
        'approved': approved_bookings,
    }
    return render(request, 'manager_dashboard.html', context)


@user_passes_test(lambda u: u.is_staff)
def update_booking_status(request, booking_id, new_status):
    booking = get_object_or_404(Booking, id=booking_id)
    booking.status = new_status
    booking.save()

    if new_status == 'approved':
        # Prepare the HTML content
        context = {
            'name': booking.student.first_name,
            'room': booking.room.room_number,
            'amount': booking.total_price
        }
        html_message = render_to_string('emails/booking_confirmation.html', context)
        plain_message = strip_tags(html_message)  # Fallback for old email apps

        send_mail(
            subject="Pack Your Bags! Your Lux Pod is Approved",
            message=plain_message,
            from_email='concierge@luxpod.com',
            recipient_list=[booking.student.email],
            html_message=html_message,  # This sends the styled version
        )

    return redirect('manager_dashboard')


@login_required
def initiate_payment(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, student=request.user)

    if request.method == 'POST':
        phone_number = request.POST.get('phone_number')
        # In a real app, you would call the Safaricom API here.
        # For now, we simulate a successful transaction:

        # 1. Generate a fake M-Pesa Receipt Number (e.g., RCK234H98)
        receipt = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))

        # 2. Update the booking
        booking.is_paid = True
        booking.transaction_id = receipt
        booking.amount_paid = booking.room.price
        booking.save()

        messages.success(request, f"Payment successful! Receipt: {receipt}")
        return redirect('account')

    return render(request, 'payment.html', {'booking': booking})


@login_required
def download_invoice(request, booking_id):
    # Get the booking (ensure it belongs to the user and is PAID)
    booking = get_object_or_404(Booking, id=booking_id, student=request.user, is_paid=True)

    # Create the HTTP response with PDF headers
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Invoice_{booking.transaction_id}.pdf"'

    # Create the PDF object
    p = canvas.Canvas(response, pagesize=letter)
    p.setTitle(f"Invoice - {booking.transaction_id}")

    # --- Draw the Invoice Content ---
    # Header
    p.setFont("Helvetica-Bold", 24)
    p.drawString(1 * inch, 10.5 * inch, "LUX POD HOSTELS")

    p.setFont("Helvetica", 12)
    p.drawString(1 * inch, 10.2 * inch, "Official Payment Receipt")
    p.line(1 * inch, 10 * inch, 7.5 * inch, 10 * inch)

    # Details
    p.setFont("Helvetica-Bold", 12)
    p.drawString(1 * inch, 9.5 * inch, f"Receipt No: {booking.transaction_id}")
    p.drawString(1 * inch, 9.2 * inch, f"Date: {booking.created_at.strftime('%d %B, %Y')}")

    p.setFont("Helvetica", 12)
    p.drawString(1 * inch, 8.5 * inch, f"Student Name: {booking.student.first_name} {booking.student.last_name}")
    p.drawString(1 * inch, 8.2 * inch, f"Admission No: {booking.student.admission_number}")
    p.drawString(1 * inch, 7.9 * inch, f"Room Assigned: {booking.room.room_number}")

    p.line(1 * inch, 7.5 * inch, 7.5 * inch, 7.5 * inch)

    # Amount
    p.setFont("Helvetica-Bold", 14)
    p.drawString(1 * inch, 7 * inch, f"Total Amount Paid: KES {booking.amount_paid}")

    # Footer
    p.setFont("Helvetica-Oblique", 10)
    p.drawString(1 * inch, 2 * inch, "Thank you for choosing Lux Pod Hostels.")
    p.drawString(1 * inch, 1.8 * inch, "This is a computer-generated receipt and does not require a signature.")

    # Close the PDF object
    p.showPage()
    p.save()

    return response

def home(request):
    # Fetch a few available rooms to showcase
    featured_rooms = Room.objects.filter(is_available=True)[:3]
    return render(request, 'home.html', {'featured_rooms': featured_rooms})


def contact_us(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            inquiry = form.save()

            # Optional: Send an email to the Manager
            # send_mail(
            # f"New Inquiry: {inquiry.subject}",
            # f"From: {inquiry.full_name}\nEmail: {inquiry.email}\n\n{inquiry.message}",
            # 'noreply@luxpod.com',
            # ['manager@luxpod.com'],
            # )

            messages.success(request, "Your message has been sent to the Lux Pod team!")
            return redirect('contact_us')
    else:
        form = ContactForm()
    return render(request, 'contact.html', {'form': form})


@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = StudentUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated!")
            return redirect('account')
    else:
        form = StudentUpdateForm(instance=request.user)
    return render(request, 'edit_profile.html', {'form': form})

def amenities_page(request):
    amenities = Amenity.objects.all()
    return render(request, 'amenities.html', {'amenities': amenities})



def room_calendar(request):
    rooms = Room.objects.all().prefetch_related('booking_set')
    return render(request, 'calendar.html', {'rooms': rooms})







