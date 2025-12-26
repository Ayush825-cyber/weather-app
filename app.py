import tkinter as tk
from PIL import Image, ImageTk
import requests
from io import BytesIO
from datetime import datetime

# just grab your own key from openweathermap.org
API_KEY = "a24f3a62e8613dc6ba789f5588f187d3"

def get_weather(event=None):
    city = city_entry.get().strip()

    if not city:
        result_label.config(text="⚠️ Please enter a city name")
        icon_label.config(image="")
        suggestion_label.config(text="")
        return
    
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
        res = requests.get(url)
        data = res.json()

        if data.get("cod") != 200:
            result_label.config(text="❌ City not found!")
            icon_label.config(image="")
            suggestion_label.config(text="")
            return
        
        temp = data["main"]["temp"]
        feels = data["main"]["feels_like"]
        cond = data["weather"][0]["description"].lower()
        hum = data["main"]["humidity"]
        wind = data["wind"]["speed"]

        tz = data["timezone"]
        sunrise = datetime.utcfromtimestamp(data["sys"]["sunrise"] + tz).strftime('%I:%M %p')
        sunset = datetime.utcfromtimestamp(data["sys"]["sunset"] + tz).strftime('%I:%M %p')

        change_bg(cond)

        # weather icon
        icon_code = data["weather"][0]["icon"]
        img_url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"
        img_data = requests.get(img_url).content
        img = Image.open(BytesIO(img_data)).convert("RGBA")
        icon = ImageTk.PhotoImage(img)
        icon_label.config(image=icon)
        icon_label.image = icon

        # main weather text
        text = (
            f"🌡 Temp: {temp}°C (Feels {feels}°C)\n"
            f"☁ Condition: {cond.title()}\n"
            f"💧 Humidity: {hum}%\n"
            f"💨 Wind: {wind} m/s\n"
            f"🌅 Sunrise: {sunrise}\n"
            f"🌇 Sunset: {sunset}"
        )
        result_label.config(text=text)

        suggestion_label.config(text=what_to_wear(temp, cond))

    except Exception as e:
        result_label.config(text="⚠️ Error fetching data")
        icon_label.config(image="")
        suggestion_label.config(text="")
        print("Error:", e)


def what_to_wear(temp, cond):
    # clothing advice
    sug = ""
    if temp < 5:
        sug += "🧥 Heavy coat, gloves, scarf, warm boots.\n"
    elif temp < 15:
        sug += "🧣 Light jacket or sweater.\n"
    elif temp < 25:
        sug += "👕 T-shirt + jeans/light pants.\n"
    else:
        sug += "🩳 Shorts, light clothes, drink water.\n"

    # condition advice
    if "rain" in cond:
        sug += "☔ Carry an umbrella.\n"
    elif "snow" in cond:
        sug += "❄️ Snow boots + gloves.\n"
    elif "clear" in cond:
        sug += "🕶 Sunglasses recommended.\n"
    elif "storm" in cond or "thunder" in cond:
        sug += "⚡ Stay indoors.\n"

    # activity ideas
    if temp >= 15 and "rain" not in cond and "storm" not in cond:
        sug += "🏞 Good for a walk."
    elif temp < 15 and "snow" not in cond:
        sug += "☕ Cozy indoors."
    elif "snow" in cond:
        sug += "⛷ Great for winter sports!"
    else:
        sug += "📚 Chill at home."

    return sug


def change_bg(cond):
    # just basic colors based on weather type
    if "clear" in cond:
        bg, fg = "#FFD580", "black"
    elif "cloud" in cond:
        bg, fg = "#C0C0C0", "black"
    elif "rain" in cond or "drizzle" in cond:
        bg, fg = "#87AFC7", "black"
    elif "snow" in cond:
        bg, fg = "#E0FFFF", "black"
    elif "storm" in cond or "thunder" in cond:
        bg, fg = "#2F4F4F", "white"
    else:
        bg, fg = "#ADD8E6", "black"

    root.configure(bg=bg)
    title_label.configure(bg=bg, fg=fg)
    city_entry.configure(bg="white", fg="black")
    get_btn.configure(bg="#1976d2", fg="white")
    icon_label.configure(bg=bg)
    result_label.configure(bg=bg, fg=fg)
    suggestion_label.configure(bg=bg, fg=fg)


# ==== GUI setup ====
root = tk.Tk()
root.title("🌦 Weather App")
root.geometry("350x550")
root.configure(bg="#e3f2fd")

# center window
root.update_idletasks()
x = (root.winfo_screenwidth() - root.winfo_reqwidth()) // 2
y = (root.winfo_screenheight() - root.winfo_reqheight()) // 3
root.geometry(f"+{x}+{y}")

title_label = tk.Label(root, text="🌦 Weather App", font=("Arial", 20, "bold"), bg="#e3f2fd", fg="#0d47a1")
title_label.pack(pady=15)

city_entry = tk.Entry(root, width=30, font=("Arial", 14))
city_entry.pack(pady=10)
city_entry.bind("<Return>", get_weather)

get_btn = tk.Button(root, text="Get Weather", font=("Arial", 12), bg="#1976d2", fg="white", command=get_weather)
get_btn.pack(pady=10)

icon_label = tk.Label(root, bg="#e3f2fd")
icon_label.pack(pady=5)

result_label = tk.Label(root, text="", font=("Arial", 12), bg="#e3f2fd", justify="left")
result_label.pack(pady=10)

suggestion_label = tk.Label(root, text="", font=("Arial", 10, "italic"), bg="#e3f2fd", wraplength=300, justify="center")
suggestion_label.pack(pady=10)

root.mainloop()