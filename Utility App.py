import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import requests
from io import BytesIO
import threading

class MealAPI:
    @staticmethod
    def SearchName(name):
        response = requests.get(f"https://www.themealdb.com/api/json/v1/1/search.php?s={name}")
        return response.json().get('meals', [])
    
    @staticmethod
    def SearchLetter(letter):
        response = requests.get(f"https://www.themealdb.com/api/json/v1/1/search.php?f={letter}")
        return response.json().get('meals', [])
    
    @staticmethod
    def SearchDetail(id):
        response = requests.get(f"https://www.themealdb.com/api/json/v1/1/lookup.php?i={id}")
        meals = response.json().get('meals', [])
        return meals[0] if meals else None
    
    @staticmethod
    def GetRandom():
        response = requests.get(f"https://www.themealdb.com/api/json/v1/1/random.php")
        meals = response.json().get('meals', [])
        return meals[0] if meals else None

class MealApp:
    def __init__(self, root):
        self.root = root
        self.root.title("A2 Meal API")
        self.root.geometry("950x760")  
        self.root.configure(bg='#1E1B17')
        
        self.current_meal = None
        self.current_image = None
        
        self.Widgets()
        self.LoadLogo()
    
    #Function for the Logo
    def LoadLogo(self):
        try:
            logo_image = Image.open("mealdb_logo.png")
            logo_image.thumbnail((200, 200))
            self.logo = ImageTk.PhotoImage(logo_image)
            
            logo_label = tk.Label(self.root, image=self.logo, bg='#1E1B17')
            logo_label.place(x=350, y=10)
        except:
            pass
    
    #Function for the Widgets
    def Widgets(self):
        tk.Label(self.root, text="Search by Name:", bg='#1E1B17', fg='white').place(x=40, y=90)
        
        self.search_var = tk.StringVar()
        tk.Entry(self.root, textvariable=self.search_var, width=25, bg='white', fg='black').place(x=150, y=90)
        tk.Button(self.root, text="Search", command=self.Search, bg='#555555', fg='white').place(x=320, y=88)
        
        tk.Label(self.root, text="Search by Letter:", bg='#1E1B17', fg='white').place(x=420, y=90)
        
        self.letter_combo = ttk.Combobox(self.root, width=3, state="normal")
        self.letter_combo.place(x=530, y=90)
        letters = ['A','B','C','D','E','F','G','H','I','J','K','L','M','N','O','P','Q','R','S','T','U','V','W','X','Y','Z']
        self.letter_combo['values'] = letters
        self.letter_combo.bind('<<ComboboxSelected>>', self.SearchByLetter)
        
        # Random Meal Section
        tk.Label(self.root, text="Get a Random Meal:", bg='#1E1B17', fg='white').place(x=630, y=90)
        tk.Button(self.root, text="Random Meal", command=self.RandomMeal, bg='#555555', fg='white').place(x=750, y=88)
        
        # Meal Results Section
        tk.Label(self.root, text="Meal Results", font=('Arial', 11, 'bold'), bg='#1E1B17', fg='white').place(x=130, y=180)
        
        self.results_list = tk.Listbox(self.root, height=15, width=35)
        self.results_list.place(x=70, y=200)
        
        list_scrollbar = tk.Scrollbar(self.root, width=10)
        list_scrollbar.place(x=286, y=200, height=240)
        self.results_list.config(yscrollcommand=list_scrollbar.set)
        list_scrollbar.config(command=self.results_list.yview)
        self.results_list.bind('<<ListboxSelect>>', self.SelectMeal)
        
        # Ingredients section
        tk.Label(self.root, text="Ingredients", font=('Arial', 11, 'bold'), bg='#1E1B17', fg='white').place(x=130, y=480)
        
        self.ingredients_text = tk.Text(self.root, height=12, width=33)
        self.ingredients_text.place(x=40, y=500)
        
        ing_scrollbar = tk.Scrollbar(self.root, width=10)
        ing_scrollbar.place(x=310, y=500, height=195)
        self.ingredients_text.config(yscrollcommand=ing_scrollbar.set)
        ing_scrollbar.config(command=self.ingredients_text.yview)
        
        # Meal section
        self.name_label = tk.Label(self.root, text="Select a meal", 
                                  font=('Arial', 14, 'bold'), bg='#1E1B17', fg='white', 
                                  justify='center', width=50)
        self.name_label.place(x=325, y=170)
        
        self.image_label = tk.Label(self.root, borderwidth=2, relief="solid")
        self.image_label.place(x=550, y=200)
        
        # Category And Area Section
        self.category_label = tk.Label(self.root, text="", font=('Arial', 10), bg='#1E1B17', fg='white')
        self.category_label.place(x=720, y=220)
        
        self.area_label = tk.Label(self.root, text="", font=('Arial', 10), bg='#1E1B17', fg='white')
        self.area_label.place(x=420, y=220)
        
        # Instructions Section
        tk.Label(self.root, text="Instructions:", font=('Arial', 11, 'bold'), bg='#1E1B17', fg='white').place(x=350, y=385)
        
        self.instructions_text = tk.Text(self.root, height=18, width=65)
        self.instructions_text.place(x=350, y=405)
        
        ins_scrollbar = tk.Scrollbar(self.root, width=10)
        ins_scrollbar.place(x=876, y=405, height=290)
        self.instructions_text.config(yscrollcommand=ins_scrollbar.set)
        ins_scrollbar.config(command=self.instructions_text.yview)
    
    #Function for Meal Name Search
    def Search(self):
        term = self.search_var.get()
        if term:
            def do_search():
                meals = MealAPI.SearchName(term)
                self.root.after(0, self.ShowResult, meals)
            threading.Thread(target=do_search, daemon=True).start()
    
    #Function for Meal Letter Search
    def SearchByLetter(self, event):
        letter = self.letter_combo.get()
        if letter:
            def do_search():
                meals = MealAPI.SearchLetter(letter)
                self.root.after(0, self.ShowResult, meals)
            threading.Thread(target=do_search, daemon=True).start()
    
    #Function for Random Meal
    def RandomMeal(self):
        def DoRandomSearch():
            meal = MealAPI.GetRandom()
            if meal:
                self.root.after(0, self.results_list.delete, 0, tk.END)
                self.root.after(0, self.results_list.insert, tk.END, meal['strMeal'])
                self.root.after(0, self.results_list.selection_set, 0)
                self.root.after(0, self.ShowMeal, meal)
            else:
                self.root.after(0, self.results_list.delete, 0, tk.END)
                self.root.after(0, self.results_list.insert, tk.END, "Failed to load random meal")
        
        threading.Thread(target=DoRandomSearch, daemon=True).start()
    
    #Function for Meal Name Result
    def ShowResult(self, meals):
        self.results_list.delete(0, tk.END)
        if not meals:
            self.results_list.insert(tk.END, "No meals found")
        else:
            for meal in meals:
                self.results_list.insert(tk.END, meal['strMeal'])
    
    #Function for Meal Result
    def SelectMeal(self, event):
        selection = self.results_list.curselection()
        if selection:
            meal_name = self.results_list.get(selection[0])
            def get_details():
                meals = MealAPI.SearchName(meal_name)
                for meal in meals:
                    if meal['strMeal'] == meal_name:
                        details = MealAPI.SearchDetail(meal['idMeal'])
                        if details:
                            self.root.after(0, self.ShowMeal, details)
                        break
            threading.Thread(target=get_details, daemon=True).start()
    
    #Function for Meal Output
    def ShowMeal(self, meal_data):
        self.name_label.config(text=meal_data['strMeal'])
        self.category_label.config(text=f"Category: {meal_data.get('strCategory', '')}")
        self.area_label.config(text=f"Area: {meal_data.get('strArea', '')}")
        
        self.ingredients_text.delete(1.0, tk.END)
        for i in range(1, 21):
            ingredient = meal_data.get(f'strIngredient{i}', '').strip()
            measure = meal_data.get(f'strMeasure{i}', '').strip()
            if ingredient:
                self.ingredients_text.insert(tk.END, f"• {measure} {ingredient}\n")
        
        self.instructions_text.delete(1.0, tk.END)
        instructions = meal_data.get('strInstructions', 'No instructions available')
        self.instructions_text.insert(tk.END, instructions)
        
        img_url = meal_data.get('strMealThumb', '')
        if img_url:
            def load_image():
                try:
                    response = requests.get(img_url)
                    img_data = BytesIO(response.content)
                    image = Image.open(img_data)
                    image.thumbnail((150, 150))
                    self.current_image = ImageTk.PhotoImage(image)
                    self.root.after(0, self.image_label.config, {'image': self.current_image})
                except:
                    self.root.after(0, self.image_label.config, {'image': ''})
            threading.Thread(target=load_image, daemon=True).start()

if __name__ == "__main__":
    root = tk.Tk()
    app = MealApp(root)  
    root.mainloop()