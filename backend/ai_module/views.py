from django.http import StreamingHttpResponse, JsonResponse
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes, permission_classes
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.permissions import AllowAny 

from .detector import detect_from_bytes, detect_from_frame
from .camera import camera

@api_view(['GET'])
@permission_classes([AllowAny])
def video_feed(request):
    """
    Stream live camera frames as MJPEG.
    """
    def gen(cam):
        if not cam.is_running:
            cam.start()
        
        while True:
            frame = cam.get_encoded_frame()
            if frame:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')
            else:
                import time
                time.sleep(0.1)

    return StreamingHttpResponse(gen(camera),
                                 content_type='multipart/x-mixed-replace; boundary=frame')

@api_view(['POST'])
@permission_classes([AllowAny])
def control_camera(request):
    """Start or stop the camera stream."""
    cmd = request.data.get('command')
    if cmd == 'start':
        success = camera.start()
        return Response({'success': success})
    elif cmd == 'stop':
        camera.stop()
        return Response({'success': True})
    return Response({'error': 'Invalid command'}, status=400)

@api_view(['POST'])
@permission_classes([AllowAny])
def auto_detect(request):
    """Capture a frame from the live stream and detect."""
    frame = camera.get_frame()
    if frame is None:
        return Response({'error': 'Camera not available or not started'}, status=400)
    
    result = detect_from_frame(frame)
    return Response(result)


@api_view(['POST'])
@parser_classes([MultiPartParser])
def detect_plate(request):
    """
    Upload an image and detect the vehicle number plate.
    
    Expects: multipart/form-data with 'image' file field
    Returns: { vehicle_number, confidence_score, success, message }
    """
    if 'image' not in request.FILES:
        return Response(
            {'error': 'No image file provided. Send an image in the "image" field.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    image_file = request.FILES['image']

    # Validate file type
    allowed_types = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp']
    if image_file.content_type not in allowed_types:
        return Response(
            {'error': f'Invalid file type: {image_file.content_type}. Allowed: JPEG, PNG, WebP'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Read image bytes and detect
    image_bytes = image_file.read()
    result = detect_from_bytes(image_bytes)

    if result['success']:
        return Response(result)
    else:
        return Response(result, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
