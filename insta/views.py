from django.shortcuts import render
from django.core.files.storage import default_storage
from insta.detector import predict_face_shape
from django.db.models import Count
from insta.models import FacePrediction
from django.utils.timezone import now, timedelta
import uuid
import os

hairstyles = {
    "round": "Long layers, Side-swept bangs, Voluminous crown",
    "oval": "Anything! Best with bob, waves, or updos",
    "heart": "Chin-length bob, Side bangs, Wavy lob",
    "square": "Soft curls, Wispy layers, Side part",
    "diamond": "Chin-length bob, Fringe bangs, Deep side part",
    "oblong": "Curtain bangs, Waves, Shoulder length cuts",
    "long": "Layered curls, Ponytail, Loose waves"
}

def index(request):
    prediction = None
    suggestion = None
    image_urls = []
    error_message = None

    if request.method == 'POST' and request.FILES.get('photo'):
        uploaded_img = request.FILES['photo']
        
        # ✅ Create unique filename to avoid conflicts
        file_extension = uploaded_img.name.split('.')[-1] if '.' in uploaded_img.name else 'jpg'
        unique_filename = f'temp_{uuid.uuid4().hex}.{file_extension}'
        
        try:
            # Save the uploaded file
            path = default_storage.save(unique_filename, uploaded_img)
            
            # ✅ Get the absolute file path
            if hasattr(default_storage, 'path'):
                # For local file storage
                full_path = default_storage.path(path)
            else:
                # For other storage backends (like S3)
                full_path = default_storage.url(path)
            
            print(f"Saved file at: {full_path}")  # Debug print
            
            # ✅ Verify file exists before processing
            if os.path.exists(full_path):
                # Predict shape
                label = predict_face_shape(full_path)
                
                if label:
                    prediction = label.capitalize()
                    suggestion = hairstyles.get(label.lower(), "Try layers or volume")
                    
                    # Save prediction and image to DB
                    FacePrediction.objects.create(
                        face_shape=label.lower(),
                        user_ip=request.META.get('REMOTE_ADDR', '0.0.0.0'),
                        photo=uploaded_img
                    )
                else:
                    error_message = "Could not detect face in the image. Please try with a clearer photo."
            else:
                error_message = "Failed to save uploaded image. Please try again."
                
        except Exception as e:
            print(f"Error processing image: {e}")
            error_message = f"Error processing image: {str(e)}"
            
        finally:
            # ✅ Clean up temporary file
            try:
                if 'path' in locals() and default_storage.exists(path):
                    default_storage.delete(path)
            except:
                pass  # Ignore cleanup errors

    return render(request, 'index.html', {
        'face_shape': prediction,
        'suggestion': suggestion,
        'image_urls': image_urls,
        'error_message': error_message,
    })

def dashboard(request):
    # Pie chart
    shape_counts = FacePrediction.objects.values('face_shape').annotate(count=Count('face_shape'))
    labels = [s['face_shape'].capitalize() for s in shape_counts]
    data = [s['count'] for s in shape_counts]

    # Weekly trend
    past_week = now() - timedelta(days=7)
    weekly_data_qs = (
        FacePrediction.objects
        .filter(timestamp__gte=past_week)
        .extra({'day': "date(timestamp)"})
        .values('day')
        .annotate(count=Count('id'))
        .order_by('day')
    )

    # Prepare day/count lists
    bar_labels = [str(item['day']) for item in weekly_data_qs]
    bar_data = [item['count'] for item in weekly_data_qs]

    # Recent predictions
    recent_predictions = FacePrediction.objects.order_by('-timestamp')[:10]

    return render(request, 'dashboard.html', {
        'labels': labels,           # pie chart labels
        'data': data,               # pie chart values
        'bar_labels': bar_labels,   # x-axis for bar chart
        'bar_data': bar_data,       # y-axis for bar chart
        'recent_predictions': recent_predictions  # table rows
    })