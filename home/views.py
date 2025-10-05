from django.shortcuts import render, redirect
import os
from django.http import HttpResponse


df = None

def home(request):
    return render(request, 'home.html')

from django.core.files.storage import FileSystemStorage
def upload(request):
    if request.method == 'POST' and request.FILES.get('file'):
        file = request.FILES['file']
        fs = FileSystemStorage()
        file_path = fs.save(file.name, file)  # Save file to media folder
       
        # Store the filename in Django session
        request.session['recent_file'] = file.name  
       
        #return redirect('view_data')  # Redirect to view_data without file_name
        return render(request, "upload.html", {"file_path": file_path})

    return render(request, 'upload.html')

from django.http import HttpResponse
from django.conf import settings
import pandas as pd
def view_data(request):
    global df
    # Retrieve the most recently uploaded file from session
    file_name = request.session.get('recent_file')

    if not file_name:
        return HttpResponse("No file uploaded yet.", status=400)

    file_path = os.path.join(settings.MEDIA_ROOT, file_name)

    # Check if the file exists
    if not os.path.exists(file_path):
        return HttpResponse("File not found.", status=404)

    # Load the CSV file
    df = pd.read_csv(file_path)

    # Convert DataFrame to a list of dictionaries
    data = df.to_dict(orient="records")

    return render(request, "view_data.html", {"data": data, "file_name": file_name})

def data_cleaning(df):
    df.dropna(inplace=True)

    fuel_dict = { "Diesel" : 0, "Petrol" : 1, "LPG" : 2, "CNG" : 3 }
    df.fuel = df.fuel.map(fuel_dict)

    seller_dict = {"Individual" : 0, "Dealer" : 1, "Trustmark Dealer" : 2 }
    df.seller_type = df.seller_type.map(seller_dict)

    t_dict = { "Manual" : 0, "Automatic" : 1 }
    df.transmission = df.transmission.map(t_dict)

    owner_dict = {'First Owner' : 0, 'Second Owner' : 1, 'Third Owner' : 2,
        'Fourth & Above Owner' : 3, 'Test Drive Car' : 4 }
    df.owner = df.owner.map(owner_dict)

    df['mileage'] = df.mileage.str.replace(" kmpl","").str.replace(" km/kg", "").astype(float)
    df['engine'] = df.engine.str.replace(" CC", "").astype(int)
    df['max_power']=df.max_power.str.replace(" bhp", "").astype(float)

    df.drop(['torque'], axis=1, inplace=True)
    df.drop(['name'], axis=1, inplace=True)

    return df

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import joblib
def train(request):
    global df  # Access the global df

    if df is not None and not df.empty:  # Check if df is loaded and not empty
        df = data_cleaning(df)  # Fixed function name

        x = df.drop(columns=['selling_price'], axis=1)
        y = df['selling_price']

        xtrain, xtest, ytrain, ytest = train_test_split(x, y, test_size=0.2, random_state=42)

        model = RandomForestRegressor()
        model.fit(xtrain, ytrain)  # Train model

        model_path = os.path.join(settings.MEDIA_ROOT, 'ml_model.pkl')  # Save inside MEDIA_ROOT
        joblib.dump(model, model_path)  

        # return render(request, 'train.html', {'message': 'Model Trained Successfully!'})
        return render(request, 'train.html', {
            'message': f'Model Trained Successfully! Save at location: {model_path}'
        })

    return render(request, 'train.html', {'message': 'Model Not Trained Successfully! No data found.'})

def predict(request):
    global df
    if request.method == "POST":
        year = int(request.POST["year"])
        km = float(request.POST["km"])
        fuel = int(request.POST["fuel"])
        seller_type = int(request.POST["seller_type"])
        transmission = int(request.POST["transmission"])
        owner = int(request.POST["owner"])
        mileage = float(request.POST["mileage"])
        engine = int(request.POST["engine"])
        max_power = float(request.POST["max_power"])
        seats = int(request.POST["seats"])
       
        # Make prediction
        model_path = os.path.join(settings.MEDIA_ROOT, 'ml_model.pkl')
        model = joblib.load(model_path)

        # Create input DataFrame with correct columns
        col = ['year', 'km_driven', 'fuel', 'seller_type', 'transmission', 'owner', 'mileage', 'engine', 'max_power', 'seats']
        input_data = pd.DataFrame([[year, km, fuel, seller_type, transmission, owner, mileage, engine, max_power, seats]], columns=col)
        prediction = model.predict(input_data)[0]

        return render(request, "predict.html", {"prediction": round(prediction, 2)})
        #return HttpResponse(f"prediction: {prediction}")

    return render(request, "predict.html")


from home.models import Register
def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        name = request.POST.get('name')
        mobile = request.POST.get('mobile')
        email = request.POST.get('email')
        password = request.POST.get('password')

        # Save user data to database
        new_register = Register(
            name=name,
            username=username,
            mobile=mobile,
            email=email,
            password=password
        )
        new_register.save()

        return HttpResponse("User registered successfully")

    return render(request, 'register.html')

from home.models import Register
def login(request):
    message = ""
    message_type = ""

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        # Check if user exists in the database
        user = Register.objects.filter(username=username, password=password).first()

        if user:
            message = "Login successful!"
            message_type = "success"
        else:
            message = "Invalid username or password."
            message_type = "error"

    return render(request, "login.html", {"message": message, "message_type": message_type})

def services(request):
    return render(request, 'services.html')

def about(request):
    return render(request, 'about.html')

def contactus(request):
    return render(request, 'contactus.html')

def links(request):
    return render(request, 'links.html')
    
def graph(request):
    return render(request, 'graph.html')







