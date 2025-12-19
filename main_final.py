from customtkinter import *
from tkinter import Spinbox,Listbox
from tkinter import ttk # for listbox
import mysql.connector
from PIL import Image, ImageTk, ImageDraw # for jpeg image and image control
from CTkMessagebox import CTkMessagebox
import random
from time import strftime
import winsound
import customtkinter


def show_frame(frame):
    # Hide all frames before showing the new frame
    for f in (home_frame,recipe_frame,inventory_frame,cooking_frame):
        f.pack_forget()

    # Showing the current frame
    frame.pack(fill=BOTH,expand=TRUE)

    if frame==cooking_frame: # to automatically show all available recipes when shift to cooking frame
        available_recipes()
    elif frame==recipe_frame:
        show_recipes()
    elif frame==inventory_frame:
        clear_view() # cz we want to refresh all the things when we cam to inventory

def play_sound():
    winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS | winsound.SND_ASYNC)

"FUNCTIONS FOR INVENTORY FRAME"
# Function to add ingrediant in inventory frame
def add_ingrediant():
    # Connect to MySQL
    my_connection = mysql.connector.connect(host="127.0.0.1",user="root",password="password",database="recipe_db")
    my_cursor=my_connection.cursor()

    # getting values from name_var,quantity_var,unit_var
    try:
        name=name_var.get()
        quantity=int(quantity_var.get())
        unit=unit_var.get()
        if name and unit and unit!="Select Option": # quantity not necessay required cz in mysql default quantity is 0
            my_cursor.execute("INSERT INTO ingrediants (name,quantity,unit) VALUES (%s,%s,%s)",(name,quantity,unit))
            my_connection.commit()
            my_cursor.execute("SELECT ingrediant_id FROM ingrediants WHERE name=%s",(name,))
            ingrediant_id=my_cursor.fetchone()

            # print(ingrediant_id[-1][0])  # [(1,),(2,)] etc by fetchall() but we can do by another way fetchone() and ingrediant_id would be selected by name and then we can use [0] to get it

            tree_view.insert("",END,values=(ingrediant_id[0],name,quantity,unit))
        else:
            CTkMessagebox(title="Error",message="Give Required Values")
            play_sound()
    except ValueError:
        CTkMessagebox(title="Error",message="Give correct data")
        play_sound()
    else:    
        name_entry.delete(0,END)
        quantity_spin.delete(0,END)
        unit_option.set("Select Option")
    finally:
        my_connection.close()
        my_cursor.close()


# Function to clear the view in inventory
def clear_view():
    name_entry.delete(0,END)
    quantity_spin.delete(0,END)
    unit_option.set("Select Option")
    for item in tree_view.get_children():
        tree_view.delete(item)

    
# Function to delete ingrediant in inventory frame
def delete_ingrediant():
    # Connect to MySQL
    my_connection = mysql.connector.connect(host="127.0.0.1",user="root",password="password",database="recipe_db")
    my_cursor=my_connection.cursor()
    try:
        # getting value from name_var
        name_ingrediant=name_var.get().strip()

        selected_row=tree_view.focus() # eg. I001
        # print(selected_row) # printing for understanding

        # Either delete by selecting row or just by giving it's details simply name
        if selected_row :
            id=tree_view.item(selected_row,"values")[0] # eg. I001 ==> ('6', 'fh', '2', 'g')
            # print(id)
            my_cursor.execute("DELETE FROM ingrediants WHERE ingrediant_id=%s",(id,))
            my_connection.commit()
            clear_view()
            show_ingrediant() # inside if cz i dont want to show when pressing delete
            CTkMessagebox(title="",message=f"{name_ingrediant} Deleted Successfully")
            play_sound()
        elif name_ingrediant:
            my_cursor.execute("DELETE FROM ingrediants where name=%s",(name_ingrediant,))
            my_connection.commit()
            clear_view()
            show_ingrediant()  # inside if cz i dont want to show when pressing delete
            CTkMessagebox(title="Error",message=f"{name_ingrediant} Deleted Successfully")
            play_sound()
        else:
            CTkMessagebox(title="Error",message="No Value")
            play_sound()

    finally:
        my_connection.close()
        my_cursor.close()


# Function to update ingrediant in inventory frame
def update_ingrediant():
    # Connect to MySQL
    my_connection = mysql.connector.connect(host="127.0.0.1",user="root",password="password",database="recipe_db")
    my_cursor=my_connection.cursor()
    try:
        # getting values from variables
        
        selected_row=tree_view.focus()
        name=name_var.get()
        quantity=quantity_var.get()
        unit=unit_var.get()

        if (name == "" or unit=="Select Option" and not(selected_row)):
            # CTkMessagebox(title="Error",message="Not All values Given")
            raise Exception

        # similar to delete case we are updating by selection or by giving name and changing values
        if selected_row :
            id=tree_view.item(selected_row,"values")[0] # eg. I001 ==> ('6', 'rice', '2', 'g')
            # print(id)
            my_cursor.execute("UPDATE ingrediants SET name=%s,quantity=%s,unit=%s WHERE ingrediant_id=%s",(name,quantity,unit,id))
            my_connection.commit()
            show_ingrediant()
        elif not(selected_row):
            my_cursor.execute("UPDATE ingrediants SET quantity=%s,unit=%s WHERE name=%s",(quantity,unit,name))
            my_connection.commit()
            show_ingrediant()

    except Exception:
        CTkMessagebox(title="Error",message="Some values missing")
        play_sound()

    except ValueError:
        CTkMessagebox(title="Error",message="Give Correct Data")
        play_sound()

    my_connection.close()
    my_cursor.close()


# Function to show ingrediant in inventory frame
def show_ingrediant():
    # Connect to MySQL
    my_connection = mysql.connector.connect(host="127.0.0.1",user="root",password="password",database="recipe_db")
    my_cursor=my_connection.cursor()

    for item in tree_view.get_children():
        tree_view.delete(item)

    my_cursor.execute("SELECT ingrediant_id,name,quantity,unit FROM ingrediants")
    data=my_cursor.fetchall()
    for row in data:
        tree_view.insert("",END,values=row)  # "" (an empty string) represents the top-level of the tree, END Specifies that the new item should be inserted at the end of the current items

    my_connection.close()
    my_cursor.close()


# This function continuously checks that whether tree view'row is clicked? due to bind
def on_select(event):
    name_entry.delete(0,END)
    quantity_spin.delete(0,END)
    unit_option.set("Select Option")
    selcted_row=tree_view.focus() 
    if selcted_row: # jab tak selected hai tab tak insert rahengi values agar koi clear kardia tu bind wala hat jayega kio ka koi tree view mai select hi nahi hoga or phir entries clear hujayengi clear ki waja se tu phir insert kia karega isliye error araha tha jo k if se sahi hogaya
        data=tree_view.item(selcted_row,"values") # ('20','rice','4','Kg')
        # print(data)
        name_entry.insert(0,data[1])
        quantity_spin.insert(0,data[2])
        unit_option.set(data[3])
"FUNCTIONS FOR INVENTORY FRAME ENDED HERE"


"FUNCTIONS FOR RECIPE FRAME"
# Function to add ingrediant in recipe
def add_recipe_imgrediant():
    recipe_name=recipe_name_var.get()
    ingrediant_name=ingrediant_name_var.get()
    quantity=ingrediant_quantity_var.get()
    unit=ingrediant_unit_var.get()

    current_ingrediant=[] # it will store the current ingrediant in recipe_treeview
    for item in recipe_treeview.get_children():
        data=recipe_treeview.item(item,"values")
        name=data[0]
        current_ingrediant.append(name)


    if ingrediant_name and quantity and unit and unit!="Select Option":
        if ingrediant_name not in current_ingrediant:
            recipe_treeview.insert("",END,values=(ingrediant_name,quantity,unit))
        else:
            CTkMessagebox(title="Error",message="Duplicate Entry Found")
            play_sound()
    
    ingrediant_name_entry.delete(0,END)
    ingrediant_quantity_spinbox.delete(0,END)
    ingrediant_unit_option.set("Select Option")


# Function to update ingrediant in recipe
def update_recipe_ingrediant():

    selected_row=recipe_treeview.focus()
    ingrediant_name=ingrediant_name_var.get()
    quantity=ingrediant_quantity_var.get()
    unit=ingrediant_unit_var.get()

    recipe_treeview.item(selected_row, values=(ingrediant_name,quantity,unit))

    # now deleting things for better user experience
    recipe_treeview.selection_remove(selected_row) # this is removing blue line
    recipe_treeview.focus("") # this is removing actual focus
    ingrediant_name_entry.delete(0,END)
    ingrediant_quantity_spinbox.delete(0,END)
    ingrediant_unit_option.set("Select Option")


# Function to delete ingrediant in recipe
def delete_recipe_ingrediant():
    selected_row=recipe_treeview.focus()
    if selected_row:
        recipe_treeview.delete(selected_row)


# Function to save recipe
def save_recipe():
    # Connect to MySQL
    my_connection = mysql.connector.connect(host="127.0.0.1",user="root",password="password",database="recipe_db")
    my_cursor=my_connection.cursor()

    recipe=[]
    ingrediantname=[]
    # print(recipe)

    my_cursor.execute("SELECT recipe_name FROM recipe")
    data=my_cursor.fetchall() # eg. [('biryani',),('halem',),('mand',),(pulao,)]
    print(data)
    for name in data:
        name=name[0] 
        recipe.append(name)
    # print(recipe)
    # print(recipe)      # eg. ['biryani', 'halem', 'mandi', 'pulao']

    my_cursor.execute("SELECT name FROM ingrediants")
    data1=my_cursor.fetchall() 
    for name in data1:
        name=name[0]
        if name.strip():
            ingrediantname.append(name)
    # print(ingrediantname)

    recipe_name=recipe_name_entry.get().strip()

    if recipe_name in recipe: 
        my_cursor.execute("DELETE FROM recipe WHERE recipe_name=%s",(recipe_name,))
        my_connection.commit()
    
        my_cursor.execute("INSERT INTO recipe (recipe_name) VALUES (%s)",(recipe_name,))
        my_connection.commit()

        my_cursor.execute("SELECT recipe_id FROM recipe WHERE recipe_name=%s",(recipe_name,))
        data=my_cursor.fetchone() # eg. (4,)
        recipe_id=data[0]
    else:
        my_cursor.execute("INSERT INTO recipe (recipe_name) VALUES (%s)",(recipe_name,))
        my_connection.commit()

        my_cursor.execute("SELECT recipe_id FROM recipe WHERE recipe_name=%s",(recipe_name,))
        data=my_cursor.fetchone() # eg. (4,)
        recipe_id=data[0]

    # saving new recipe
    for item in recipe_treeview.get_children():
        data=recipe_treeview.item(item,"values") # eg. ('rice', '5', 'Kg')
        ingrediant_name=data[0]
        quantity=data[1]
        unit=data[2]

        if ingrediant_name not in ingrediantname: # if no such ingrediant in inventory then create it
            my_cursor.execute("INSERT INTO ingrediants (name,quantity,unit) VALUES (%s,%s,%s)",(ingrediant_name,0,unit))
            my_connection.commit()

            # now selecting ingrediant id from ingrediants and if not then we will create one
        my_cursor.execute("SELECT ingrediant_id FROM ingrediants WHERE name=%s",(ingrediant_name,))
        data2=my_cursor.fetchone() # (ingrediant_id,)
            

        if data2:
            ingrediant_id=data2[0]

            # Now Inserting recipe id,ingredient id and given quantity and unit into recipe_ingrediants 
            my_cursor.execute("INSERT INTO recipe_ingrediants (recipe_id,ingrediant_id,required_quantity,ingrediant_unit) VALUES (%s,%s,%s,%s)",(recipe_id,ingrediant_id,quantity,unit))
            my_connection.commit()

    # closing connections
    my_connection.close()
    my_cursor.close()
    recipe.clear()
    ingrediantname.clear()
    clear_recipe_frame()

    
# Function to clear recipe frame
def clear_recipe_frame():
    recipe_name_entry.delete(0,END)
    ingrediant_name_entry.delete(0,END)
    ingrediant_quantity_spinbox.delete(0,END)
    ingrediant_unit_option.set("Select Option")
    for item in show_recipe_treeview.get_children():
        show_recipe_treeview.delete(item)
    for item in recipe_treeview.get_children():
        recipe_treeview.delete(item)

    recipe_treeview.focus("")
    show_recipe_treeview.focus("")
    show_recipes() # now after clearing all i want to show my recipes 
    

# Funtion to clear ingrediant
def clear_recipe_ingrediant():
    ingrediant_name_entry.delete(0,END)
    ingrediant_quantity_spinbox.delete(0,END)
    ingrediant_unit_option.set("Select Option")


# Function to automatically show recipes in recipe frame when user clicks on recipe
def show_recipes():
    # calculation() # now it will calculate each detail for every single ingrediant in every recipe
    for item in show_recipe_treeview.get_children():
        show_recipe_treeview.delete(item)
    # Connect to MySQL
    my_connection = mysql.connector.connect(host="127.0.0.1",user="root",password="password",database="recipe_db")
    my_cursor=my_connection.cursor()
    my_cursor.execute("SELECT recipe_name FROM recipe")
    data=my_cursor.fetchall()
    for recipe_name in data:
        recipename=recipe_name[0]
        show_recipe_treeview.insert("",END,values=recipename)


# Function to delete particular recipe
def delete_recipe():
    # Connect to MySQL
    my_connection = mysql.connector.connect(host="127.0.0.1",user="root",password="password",database="recipe_db")
    my_cursor=my_connection.cursor()
    recipe=[] # it will store recipe names which are in database
    my_cursor.execute("SELECT recipe_name FROM recipe")
    recipenames=my_cursor.fetchall()
    # getting recipe names from database in recipe table
    for recipename in recipenames:
        recipename=recipename[0]
        recipe.append(recipename)

    recipe_name=recipe_name_entry.get()
    
    if recipe_name:
        if recipe_name in recipe:
            my_cursor.execute("SELECT recipe_id FROM recipe WHERE recipe_name=%s",(recipe_name,))
            recipe_id=my_cursor.fetchone()[0]
            # print(recipe_id)
            my_cursor.execute("DELETE FROM recipe WHERE recipe_id=%s",(recipe_id,))
            my_connection.commit()
            clear_recipe_frame()
        else:
            CTkMessagebox(title="Error",message="No Such recipe to delete")
            play_sound()
    else:
        CTkMessagebox(title="Error",message="Give recipe name")
        play_sound()
            
    my_connection.close()
    my_cursor.close()

    
# it is an event which handles the click on show_recipe_treeview
def show_recipe_treeview_onselect(event):
    # is mai se kisi per bhi click kare tu wo dosre treeview mai is name k sare ingrediant with quantity and unit dikha de
    # Connect to MySQL
    my_connection = mysql.connector.connect(host="127.0.0.1",user="root",password="password",database="recipe_db")
    my_cursor=my_connection.cursor()

    # deleteing all the old stuff to show new required one
    recipe_name_entry.delete(0,END)
    ingrediant_name_entry.delete(0,END)
    ingrediant_quantity_spinbox.delete(0,END)
    ingrediant_unit_option.set("Select Option")

    for item in recipe_treeview.get_children():
        recipe_treeview.delete(item)

    selected_row=show_recipe_treeview.focus() # I001
    if selected_row:
        data=show_recipe_treeview.item(selected_row,"values") # ('biryani',)
        recipe_name=data[0]

        recipe_name_entry.insert(END,recipe_name)
        # extracting required quantity of ingrediants of the required recipe name
        my_cursor.execute("""SELECT recipe_ingrediants.ingrediant_id , recipe_ingrediants.required_quantity , recipe_ingrediants.ingrediant_unit
                        FROM recipe_ingrediants 
                        WHERE recipe_ingrediants.recipe_id IN
                        (SELECT recipe_id FROM recipe where recipe_name=%s)""",(recipe_name,))
        data=my_cursor.fetchall() # eg. for one==> [(1, 6.0, 'Kg')]  for many==> [(1, 6.0, 'Kg'),(2,8,'g')] so on

        for i in range(len(data)):
            ingrediant_id=data[i][0]
            # print(ingrediant_id)
            quantity=data[i][1]
            unit=data[i][2]
            # since we extract ingrediant_id,quantity,unit now we will get its name
            my_cursor.execute("SELECT name FROM ingrediants WHERE ingrediant_id=%s",(ingrediant_id,))
            ingrediant_name=my_cursor.fetchone()[0]
            recipe_treeview.insert("",END,values=(ingrediant_name,quantity,unit))


    my_connection.close()
    my_cursor.close()


# it is an event which handles the click on recipe_treeview    
def recipe_treeview_onselect(event):
    ingrediant_name_entry.delete(0,END)
    ingrediant_quantity_spinbox.delete(0,END)
    ingrediant_unit_option.set("Select Option")

    selected_row=recipe_treeview.focus() 
    if selected_row:
        data=recipe_treeview.item(selected_row,"values") # eg. ('rice', '1.0', 'Kg')
        ingrediant_name=data[0]
        quantity=data[1]
        unit=data[2]

        ingrediant_name_entry.insert(END,ingrediant_name)
        ingrediant_quantity_spinbox.insert(END,quantity)
        ingrediant_unit_option.set(unit)
"FUNCTIONS FOR RECIPE FRAME ENDED HERE"


"FUNCTIONS FOR COOKING FRAME STARTS HERE"
# Function which will start cooking on basis of calculation function
def start_cooking():
    try:
        # Connect to MySQL
        my_connection = mysql.connector.connect(host="127.0.0.1",user="root",password="password",database="recipe_db")
        my_cursor=my_connection.cursor()
        # taking recipe name from recipe_name_search_var
        recipe_name=recipe_name_search_var.get()
        my_cursor.execute("SELECT recipe_name FROM recipe")
        data=my_cursor.fetchall()
        database_recipe=[]
        for recipename in data:
            recipe=recipename[0]
            database_recipe.append(recipe)
        if recipe_name in database_recipe:
            # extracting required quantity of ingrediants of the given recipe name
            my_cursor.execute("""SELECT recipe_ingrediants.ingrediant_id , recipe_ingrediants.required_quantity , recipe_ingrediants.ingrediant_unit
                            FROM recipe_ingrediants 
                            WHERE recipe_ingrediants.recipe_id IN
                            (SELECT recipe_id FROM recipe where recipe_name=%s)""",(recipe_name,))
            # it is the ingrediant id's and quantity's of that recipe
            ingrediant_id_quantity_unit=my_cursor.fetchall() # [(ingrediant_id,required_quantity,ingrediant_unit),...]

            can_cook=True # to check whether recipe can cook or not

            for ingrediant in ingrediant_id_quantity_unit:
                ingrediant_id=ingrediant[0] 
                required_quantity=ingrediant[1]
                ingrediant_unit=ingrediant[2]

                # converting the quantity in smaller unit
                if ingrediant_unit=="Kg":
                    required_quantity=required_quantity*1000 # this is now converted into grams
                elif ingrediant_unit=="g":
                    required_quantity=required_quantity
                elif ingrediant_unit=="L":
                    required_quantity=required_quantity*1000 # this is now converted into ml
                elif required_quantity=="ml":
                    required_quantity=required_quantity

                print("This is required quantity",required_quantity)

                # now checking if this ingrediant have enough quantity in our inventory
                my_cursor.execute("SELECT quantity,unit FROM ingrediants WHERE ingrediant_id=%s",(ingrediant_id,))
                quantity_unit=my_cursor.fetchone()# eg. (quantity,unit)
                available_quantity=quantity_unit[0] 
                available_unit=quantity_unit[1]

                if available_unit=="Kg":
                    available_quantity=available_quantity*1000 # this is now converted into grams
                elif available_unit=="g":
                    available_quantity=available_quantity
                elif available_unit=="L":
                    available_quantity=available_quantity*1000 # this is now converted into ml
                elif available_unit=="ml":
                    available_quantity=available_quantity
                    
                print("This is available quantity",available_quantity)

                if available_quantity<required_quantity:
                    can_cook=False
                    CTkMessagebox(title="Information",message="Insufficient ingrediants")
                    play_sound()
                    break # come out of a loop if any of the ingrediant quantity is less
                
                if available_unit=="Kg" or available_unit=="L":
                    quantity_left=float((available_quantity-required_quantity)/1000)
                    print("Quantity left",quantity_left)
                else:
                    quantity_left=available_quantity-required_quantity
                    print("Quantity left",quantity_left)


                if can_cook:
                    my_cursor.execute("UPDATE ingrediants SET quantity=%s WHERE ingrediants.ingrediant_id=%s",(quantity_left,ingrediant_id))
                    my_connection.commit()
                
                CTkMessagebox(title="Information",message="Cooking started")
                play_sound()
            
            available_recipes() # this is because when recipe created than we again checks for ingrediants in our inventory to display them in green and red
        else:
            raise ValueError()
    except ValueError:
        CTkMessagebox(title="Error",message=f"{recipe_name} not found")
        play_sound()


    finally:
        my_connection.close()
        my_cursor.close()


# Function to automatically show all recipes after calculation in green and red color
def available_recipes():
    list_box_cooking.delete(0,END)
    calculation()
    print(recipes_available)
    print(recipes_not_available)
    for name in recipes_available:
        list_box_cooking.insert(END,name)
        index=list_box_cooking.size()-1  # getting index of newly added item 

        list_box_cooking.itemconfig(index, {"fg":"green","bg":"lightgreen"})
    for name in recipes_not_available:
        list_box_cooking.insert(END,name)
        index=list_box_cooking.size()-1  # getting index of newly added item 

        list_box_cooking.itemconfig(index, {"fg":"red","bg":"pink"})


# This function is being by cooking frame and recipe frame both for calculating required ingrediants 
def calculation():
    global recipes_available,recipes_not_available
    recipes_available=[] # it will store all the available reccipes after calculating everything
    recipes_not_available=[] # it will store all the reccipes which cant be cook after calculating everything

    # Connect to MySQL
    my_connection = mysql.connector.connect(host="127.0.0.1",user="root",password="password",database="recipe_db")
    my_cursor=my_connection.cursor()

    # Selecting all recipe names
    my_cursor.execute("SELECT recipe_name FROM recipe")
    recipe_names=my_cursor.fetchall() # eg. [(recipe1,),(recipe2,),...]

    # looping through each recipe name
    for recipe_name in recipe_names:
        recipe_name=recipe_name[0]
        # extracting required quantity of ingrediants of the given recipe name
        my_cursor.execute("""SELECT recipe_ingrediants.ingrediant_id , recipe_ingrediants.required_quantity , recipe_ingrediants.ingrediant_unit
                        FROM recipe_ingrediants 
                        WHERE recipe_ingrediants.recipe_id IN
                        (SELECT recipe_id FROM recipe where recipe_name=%s)""",(recipe_name,))
        # it is the ingrediant id's and quantity's of that recipe
        ingrediant_id_quantity_unit=my_cursor.fetchall() # [(ingrediant_id,required_quantity,ingrediant_unit),...]

        can_cook=True # to check whether recipe can cook or not

        for ingrediant in ingrediant_id_quantity_unit:
            ingrediant_id=ingrediant[0] 
            required_quantity=ingrediant[1]
            ingrediant_unit=ingrediant[2]

            # converting the quantity in smaller unit
            if ingrediant_unit=="Kg":
                required_quantity=required_quantity*1000 # this is now converted into grams
            elif ingrediant_unit=="g":
                required_quantity=required_quantity
            elif ingrediant_unit=="L":
                required_quantity=required_quantity*1000 # this is now converted into ml
            elif required_quantity=="ml":
                required_quantity=required_quantity

            # print("This is required quantity",required_quantity)

            # now checking if this ingrediant have enough quantity in our inventory
            my_cursor.execute("SELECT quantity,unit FROM ingrediants WHERE ingrediant_id=%s",(ingrediant_id,))
            quantity_unit=my_cursor.fetchone()# eg. (quantity,unit)
            available_quantity=quantity_unit[0] 
            available_unit=quantity_unit[1]

            if available_unit=="Kg":
                available_quantity=available_quantity*1000 # this is now converted into grams
            elif available_unit=="g":
                available_quantity=available_quantity
            elif available_unit=="L":
                available_quantity=available_quantity*1000 # this is now converted into ml
            elif available_unit=="ml":
                available_quantity=available_quantity
                
            # print("This is available quantity",available_quantity)

            if available_quantity<required_quantity:
                can_cook=False
                recipes_not_available.append(recipe_name)
                break # come out of a loop if any of the ingrediant quantity is less
 

        if can_cook:
                if recipe_name not in recipes_available:
                    recipes_available.append(recipe_name)
                # print(recipe_name)
        
    # print(recipes_available)
    my_connection.close()
    my_cursor.close()


# it is an event which handles the click on listbox 
def on_select_listbox(event):
    recipe_search_entry.delete(0,END)
    selcted_row=list_box_cooking.curselection()
    if selcted_row: 
        recipe_name=list_box_cooking.get(selcted_row[0])
        recipe_search_entry.insert(END,recipe_name)   
"FUNCTIONS FOR COOKING FRAME ENDED HERE"


"FUNCTION FOR HOME FRAME STYLING"
# Function which shows sliding text on home frame
def sliding():
    global index,text
    text_color=["red","yellow","orange"]
    if index>=len(txt):
        index=0
        text=""
        color=random.choice(text_color) # choosing random color for slide text
        sliding_text_label.configure(text_color=color)
        sliding()
    else:
        text+=txt[index]
        sliding_text_label.configure(text=text)
        sliding_text_label.after(150,sliding)
        index+=1


# Function which shows clock
def update_clock():
    current_time = strftime('%I:%M:%S %p')  # 12-hour format with AM/PM
    clock_label.configure(text=current_time)
    clock_label.after(1000, update_clock)
"FUNCTION FOR HOME FRAME STYLING ENDED HERE"


# Function to set up all UI frames and widgets
def setup_ui():
    # MAKING WIDGETS AND FRAMES GLOBAL
    global home_frame,recipe_frame,inventory_frame,cooking_frame # making frames global

    global tree_view,name_entry,quantity_spin,unit_option # making inventory frame widgets global
    global name_var,quantity_var,unit_var # making inventory frame variables golbal

    global recipe_name_var,ingrediant_name_var,ingrediant_quantity_var,ingrediant_unit_var # making recipe frame variables global
    global recipe_treeview,show_recipe_treeview,recipe_name_entry,ingrediant_name_entry,ingrediant_quantity_spinbox,ingrediant_unit_option# making recipe frame widgets global

    global recipe_search_entry,recipe_name_label,list_box_cooking # making cooking frame widgets variable
    global recipe_name_search_var # making cooking frame variable global

    # ALL THE FRAMES
    home_frame=CTkFrame(root)
    recipe_frame=CTkFrame(root)
    inventory_frame=CTkFrame(root)
    cooking_frame=CTkFrame(root)

    global clock_label
    clock_label = CTkLabel(root,text="",font=("Helvetica", 25, "bold"),text_color="white",
    fg_color="red",padx=10,pady=5)
    clock_label.place(relx=0.75, rely=0.06)
    update_clock()

    # HOME FRAME WIDGETS

    
    # placing image of jpg type
    # Load the image and resize it to a square
    dirname = os.path.dirname(__file__)
    # print("dirname",dirname)
    imagePath = os.path.join(dirname, 'chef_image.jpg')
    image = Image.open(imagePath).resize((400, 400)).convert("RGBA")  # Resize to square

    # Create a circular mask
    mask = Image.new("L", (400, 400), 0)  # Create mask of same size as image
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, 400, 400), fill=255)  # Drawing a filled circle

    # Apply the circular mask to the image
    rounded_image = Image.new("RGBA", (400, 400))
    rounded_image.paste(image, (0, 0), mask=mask)

    # Convert the rounded image to a format Tkinter can display
    photo = ImageTk.PhotoImage(rounded_image)

    # Place the rounded image on the frame
    photo_label = CTkLabel(home_frame, image=photo, text="")
    photo_label.place(relx=0.03, rely=0.35)


    # Placing the heading
    heading_label = CTkLabel(home_frame, text="KITCHEN ASSISTANT", text_color="gold1", font=("Georgia", 40, "bold"),bg_color="red",width=1000)
    heading_label.place(relwidth=1, rely=0.05) # relwidth=1 stretches the label across the window width
    global txt,sliding_text_label,index,text

    # sliding text
    text=""
    txt="Eating is a necessity But cooking is an Art"
    index=0

    # Sliding text label
    sliding_text_label=CTkLabel(home_frame,text=txt,wraplength=170,height=4,width=40,font=("Helvetica",40,"italic"),text_color="green")
    sliding_text_label.place(relx=0.8,rely=0.3)
    sliding()

    # HOME,RECIPE,INVENTORY buttons
    cooking_button=CTkButton(home_frame,text="COOKING",command= lambda : show_frame(cooking_frame),width=300,font=("Helvetica",30,"italic"),corner_radius=20,border_color="pink",fg_color="transparent",border_width=2,hover_color="yellow",text_color="darkgoldenrod3").place(relx=0.4,rely=0.4)

    recipe_button=CTkButton(home_frame,text="RECIPE",command= lambda : show_frame(recipe_frame),width=300,font=("Helvetica",30,"italic"),corner_radius=20,border_color="pink",fg_color="transparent",border_width=2,hover_color="yellow",text_color="darkgoldenrod3").place(relx=0.4,rely=0.5)

    inventory_button=CTkButton(home_frame,text="INVENTORY",command= lambda : show_frame(inventory_frame),width=300,font=("Helvetica",30,"italic"),corner_radius=20,border_color="pink",fg_color="transparent",border_width=2,hover_color="yellow",text_color="darkgoldenrod3").place(relx=0.4,rely=0.6)


    # COOKING FRAME WIDGETS
    imagePath1 = os.path.join(dirname, 'cook_image.png')
    image1 = Image.open(imagePath1).resize((600, 600)).convert("RGBA")  # Resize to square

    # Create a circular mask
    mask = Image.new("L", (600, 600), 0)  # Create mask of same size as image
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, 600, 600), fill=255)  # Drawing a filled circle

    # Apply the circular mask to the image
    rounded_image1 = Image.new("RGBA", (600, 600))
    rounded_image1.paste(image1, (0, 0), mask=mask)

    # Convert the rounded image to a format Tkinter can display
    photo1 = ImageTk.PhotoImage(rounded_image1)

    label=CTkLabel(cooking_frame,image=photo1,text="").place(relx=0.03, rely=0.25)

    heading_label = CTkLabel(cooking_frame, text="COOKING", text_color="gold1", font=("Georgia", 40, "bold"),bg_color="red",width=1000)
    heading_label.place(relwidth=1, rely=0.05)

    CTkLabel(cooking_frame,text="Recipes",font=("Georgia", 25, "bold")).place(relx=0.81,rely=0.18)
    
    # variables
    recipe_name_search_var=StringVar() # not neccessary cz it is used in places like real time updates where we want to tied value to variable

    recipe_name_label=CTkLabel(cooking_frame,text="Recipe Name",font=("Helvetica",20,"bold"),text_color="white")
    recipe_name_label.place(relx=0.4,rely=0.30)
    recipe_search_entry=CTkEntry(cooking_frame,textvariable=recipe_name_search_var)
    recipe_search_entry.place(relx=0.4,rely=0.35)


    # making buttons for cooking,home
    cooking_button=CTkButton(cooking_frame,text="Start Cooking",command=start_cooking,text_color="white",fg_color="transparent",border_color="blue",hover_color="blue",border_width=2,corner_radius=10).place(relx=0.4,rely=0.6)

    list_box_cooking=Listbox(cooking_frame,width=30,height=15,font=("Helvetica",20))
    list_box_cooking.place(relx=0.73,rely=0.25)
    list_box_cooking.bind("<<ListboxSelect>>",on_select_listbox)

    # HOME,RECIPE,INVENTORY buttons
    CTkButton(cooking_frame,text="HOME",command= lambda : show_frame(home_frame),fg_color="red",hover_color="dark orange",text_color="pink",font=("Times New Roman",20,"bold"),corner_radius=10).place(relx=0.1,rely=0.93)

    CTkButton(cooking_frame,text="RECIPE",command= lambda : show_frame(recipe_frame),fg_color="lightgreen",hover_color="yellow",text_color="green",font=("Times New Roman",20,"bold"),corner_radius=20).place(relx=0.8,rely=0.93)

    CTkButton(cooking_frame,text="INVENTORY",command= lambda : show_frame(inventory_frame),fg_color="lightgreen",hover_color="yellow",text_color="green",font=("Times New Roman",20,"bold"),corner_radius=20).place(relx=0.65,rely=0.93)

    # RECIPE FRAME WIDGETS

    heading_label = CTkLabel(recipe_frame, text="RECIPE", text_color="gold1", font=("Georgia", 40, "bold"),bg_color="red",width=1000)
    heading_label.place(relwidth=1, rely=0.05)

    # variables
    recipe_name_var=StringVar()
    ingrediant_name_var=StringVar()
    ingrediant_quantity_var=StringVar()
    ingrediant_unit_var=StringVar()

    # Recipe Treeview
    recipe_treeview=ttk.Treeview(recipe_frame,columns=("ingrediant_name","qty","unit"))

    recipe_treeview.column("#0", width=0,minwidth=0) # hiding the default column
    
    recipe_treeview.column("ingrediant_name",width=600)
    recipe_treeview.heading("ingrediant_name",text="Ingrediant")

    recipe_treeview.column("qty",width=250)
    recipe_treeview.heading("qty",text="Quantity")

    recipe_treeview.column("unit",width=250)
    recipe_treeview.heading("unit",text="Unit")

    recipe_treeview.bind("<<TreeviewSelect>>",recipe_treeview_onselect)
    recipe_treeview.place(relx=0.15,rely=0.3,width=1100)

    # Show recipe Treeview
    show_recipe_treeview=ttk.Treeview(recipe_frame,columns=("recipe_name"))

    show_recipe_treeview.column("#0", width=0,minwidth=0) # hiding the default column
    show_recipe_treeview.column("recipe_name")
    show_recipe_treeview.heading("recipe_name",text="Recipes")

    show_recipe_treeview.place(relx=0.04,rely=0.3)
    show_recipe_treeview.bind("<<TreeviewSelect>>",show_recipe_treeview_onselect)

    # making entries and listbox and spinbox

    CTkLabel(recipe_frame,text="Recipe Name",font=("Helvetica",20,"bold"),text_color="orange").place(relx=0.04,rely=0.2)
    recipe_name_entry=CTkEntry(recipe_frame,textvariable=recipe_name_var,text_color="dark orange",font=("Helvetica",20),width=730)
    recipe_name_entry.place(relx=0.15,rely=0.2)
    
    CTkLabel(recipe_frame,text="Ingrediant",font=("Helvetica",20,"bold")).place(relx=0.75,rely=0.19)
    ingrediant_name_entry=CTkEntry(recipe_frame,textvariable=ingrediant_name_var,text_color="dark orange",font=("Helvetica",20),width=135)
    ingrediant_name_entry.place(relx=0.75,rely=0.23)

    
    # CTkLabel(recipe_frame,text="Quantity",font=("Helvetica",20,"bold")).place(relx=0.37,rely=0.05)
    ingrediant_quantity_spinbox=Spinbox(recipe_frame,textvariable=ingrediant_quantity_var,from_=0,to=9999999999,font=("Helvetica",20),fg="dark orange")
    ingrediant_quantity_spinbox.place(relx=0.75,rely=0.32,height=36,width=210)

    # CTkLabel(recipe_frame,text="Unit",font=("Helvetica",20,"bold")).place(relx=0.53,rely=0.05)
    ingrediant_unit_option=CTkOptionMenu(recipe_frame,variable=ingrediant_unit_var,values=["Kg","g","L","ml"],text_color="dark orange",button_color="white",button_hover_color="orange",dropdown_fg_color="white",dropdown_hover_color="orange",fg_color="white",dropdown_text_color="goldenrod1",font=("Helvetica",17,"bold"),dropdown_font=("Times New Roman",17,"bold"))
    ingrediant_unit_option.set("Select Option")
    ingrediant_unit_option.place(relx=0.867,rely=0.23)

    
    # making buttons for add_recipe_ingrediant,save,show recipes,back
    add_recipe_ingrediant_button=CTkButton(recipe_frame,text="Add Ingrediant",fg_color="transparent",border_color="orange",border_width=1,hover_color="orange",corner_radius=30,command=add_recipe_imgrediant).place(relx=0.75,rely=0.45)

    update_recipe_ingrediant_button=CTkButton(recipe_frame,text="Update Ingrediant",fg_color="transparent",border_color="orange",border_width=1,hover_color="orange",corner_radius=30,command=update_recipe_ingrediant).place(relx=0.87,rely=0.45)

    delete_recipe_ingrediant_button=CTkButton(recipe_frame,text="Delete Ingrediant",fg_color="transparent",border_color="orange",border_width=1,hover_color="orange",corner_radius=30,command=delete_recipe_ingrediant).place(relx=0.75,rely=0.52)

    clear_recipe_ingrediant_button=CTkButton(recipe_frame,text="Clear Ingrediant",fg_color="transparent",border_color="orange",border_width=1,hover_color="orange",corner_radius=30,command=clear_recipe_ingrediant).place(relx=0.87,rely=0.52)

    save_recipe_button=CTkButton(recipe_frame,text="Save recipe",fg_color="transparent",border_color="orange",border_width=1,hover_color="orange",corner_radius=30,command=save_recipe,width=250).place(relx=0.45,rely=0.76)

    clear_recipe_button=CTkButton(recipe_frame,text="Clear",fg_color="transparent",border_color="orange",border_width=1,hover_color="orange",corner_radius=30,width=250,command=clear_recipe_frame).place(relx=0.20,rely=0.76)

    delete_recipe_button=CTkButton(recipe_frame,text="X",text_color="white",hover_color="red",border_width=2,border_color="red",fg_color="transparent",width=14,height=12,corner_radius=20,font=("Helvetica",20,"bold"),command=delete_recipe).place(relx=0.685,rely=0.76)

    CTkButton(recipe_frame,text="HOME",command= lambda : show_frame(home_frame),fg_color="red",hover_color="dark orange",text_color="pink",font=("Times New Roman",20,"bold"),corner_radius=10).place(relx=0.1,rely=0.93)

    CTkButton(recipe_frame,text="COOKING",command= lambda : show_frame(cooking_frame),fg_color="lightgreen",hover_color="yellow",text_color="green",font=("Times New Roman",20,"bold"),corner_radius=20).place(relx=0.8,rely=0.93)

    CTkButton(recipe_frame,text="INVENTORY",command= lambda : show_frame(inventory_frame),fg_color="lightgreen",hover_color="yellow",text_color="green",font=("Times New Roman",20,"bold"),corner_radius=20).place(relx=0.65,rely=0.93)


    # INVENTORY FRAME WIDGETS

    name_var=StringVar()
    quantity_var=StringVar()
    unit_var=StringVar()

    heading_label = CTkLabel(inventory_frame, text="INVENTORY", text_color="gold1", font=("Georgia", 40, "bold"),bg_color="red",width=1000)
    heading_label.place(relwidth=1, rely=0.05)

    # making entries and option menu and spin box
    CTkLabel(inventory_frame,text="Ingrediant Name",width=20,font=("Helvetica",20,"bold")).place(relx=0.15,rely=0.15)
    CTkLabel(inventory_frame,text="Quantity",width=20,font=("Helvetica",20,"bold")).place(relx=0.48,rely=0.15)
    CTkLabel(inventory_frame,text="Unit",width=20,font=("Helvetica",20,"bold")).place(relx=0.8,rely=0.15)
    name_entry=CTkEntry(inventory_frame,textvariable=name_var,width=200,font=("Helvetica",20),text_color="violet red")
    name_entry.place(relx=0.13,rely=0.2)
    quantity_spin=Spinbox(inventory_frame,textvariable=quantity_var,from_=0,to=9999999999,width=19,font=("Helvetica",20),fg="violet red")
    quantity_spin.place(relx=0.43,rely=0.2)
    unit_option=CTkOptionMenu(inventory_frame,variable=unit_var,values=["Kg","g","L","ml"],width=190,         text_color="violet red",button_color="white",button_hover_color="purple",dropdown_fg_color="white",dropdown_hover_color="purple",fg_color="white",dropdown_text_color="violet red",font=("Helvetica",20,"bold"),dropdown_font=("Times New Roman",20,"bold"))
    unit_option.place(relx=0.75,rely=0.2)
    unit_option.set("Select Option")

    # # making tree view

    # Set up the Treeview style
    style = ttk.Style()
    style.configure("Treeview.Heading",font=("Times New Roman",20,"bold"),foreground="dark orange") # for headings Treeview.Heading
    style.configure("Treeview",font=("Helvetica",20,"bold"),foreground="purple") # for body Treeview
    style.configure("Treeview",rowheight=40) # to adjust the row height b/c half half words were displaying

    tree_view=ttk.Treeview(inventory_frame,columns=("ingrediant_id","name","qty","unit"))
    # specifying each column so that we can adjust them as our will other wise it is default
    tree_view.column("#0", width=0,minwidth=0) # hiding the default column
    tree_view.column("ingrediant_id",width=0,minwidth=0) # ingrediant_id from mysql will store here and it is hidden
    tree_view.column("name", width=800, anchor="w")
    tree_view.column("qty", width=450, anchor="w")
    tree_view.column("unit", width=450, anchor="w")
    # giving names to columns by its identifiers
    tree_view.heading("ingrediant_id",text="Ingrediant Id")
    tree_view.heading("name",text="Ingrediant Name")
    tree_view.heading("qty",text="Quantity")
    tree_view.heading("unit",text="Unit")
    tree_view.place(relx=0.05,rely=0.4,width=1700,height=400)

    tree_view.bind("<<TreeviewSelect>>",on_select)

    # # ADD, DELETE, UPDATE ,SHOW ,CLEAR_view ingrediants buttons
    add_ingrediant_button=CTkButton(inventory_frame,text="Add Ingrediant",command=add_ingrediant,fg_color="transparent",border_color="purple",border_width=1,hover_color="purple",corner_radius=30).place(relx=0.05,rely=0.3)
    delete_ingrediant_button=CTkButton(inventory_frame,text="Delete Ingrediant",command=delete_ingrediant,fg_color="transparent",border_color="purple",border_width=1,hover_color="purple",corner_radius=30).place(relx=0.25,rely=0.3)
    update_ingrediant_button=CTkButton(inventory_frame,text="Update Ingrediant",command=update_ingrediant,fg_color="transparent",border_color="purple",border_width=1,hover_color="purple",corner_radius=30).place(relx=0.45,rely=0.3)
    show_ingrediant_button=CTkButton(inventory_frame,text="Show Ingrediant",command=show_ingrediant,fg_color="transparent",border_color="purple",border_width=1,hover_color="purple",corner_radius=30).place(relx=0.65,rely=0.3)
    clear_view_button=CTkButton(inventory_frame,text="Clear All",command=clear_view,fg_color="transparent",border_color="purple",border_width=1,hover_color="purple",corner_radius=30).place(relx=0.85,rely=0.3)


    # # GOTO HOME, RECIPE frame button
    CTkButton(inventory_frame,text="HOME",command= lambda : show_frame(home_frame),fg_color="red",        hover_color="dark orange",text_color="pink",font=("Times New Roman",20,"bold"),corner_radius=10).place(relx=0.1,rely=0.93)
    CTkButton(inventory_frame,text="RECIPE",command= lambda : show_frame(recipe_frame),fg_color="lightgreen",hover_color="yellow",text_color="green",font=("Times New Roman",20,"bold"),corner_radius=20).place(relx=0.65,rely=0.93)
    CTkButton(inventory_frame,text="COOKING",command= lambda : show_frame(cooking_frame),fg_color="lightgreen",hover_color="yellow",text_color="green",font=("Times New Roman",20,"bold"),corner_radius=20).place(relx=0.8,rely=0.93)


    # The first frame to be shown will be home_frame
    show_frame(home_frame)


customtkinter.set_appearance_mode("dark")      # "dark", "light" or "system"
# MAIN PROGRAM
root=CTk()
root.geometry("1920x1080")
root.title("Kitchen Assistant")

setup_ui() # It contains all the frames and widgets

root.mainloop()