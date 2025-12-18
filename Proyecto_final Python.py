import os
import json

# ==========================================
# 1. MANEJO DE ARCHIVOS (JSON HANDLER)
# ==========================================
def load_data(file_name):
    """Carga datos desde la carpeta data en formato JSON"""
    path = os.path.join("data", file_name)
    if not os.path.exists(path):
        return []
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return []

def save_data(data, file_name):
    """Guarda datos en la carpeta data"""
    if not os.path.exists("data"):
        os.makedirs("data")
    path = os.path.join("data", file_name)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# ==========================================
# 2. UTILIDADES (UTILS)
# ==========================================
def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def val_float(prompt):
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Error: Ingrese un número válido.")

def val_int(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Error: Ingrese un número entero.")

# ==========================================
# 3. LÓGICA DE NEGOCIO (SERVICES)
# ==========================================
def get_price_suggestion(base_unit, base_price, target_unit):
    """Calcula el precio sugerido según conversión (Regla 4.3.2)"""
    # kg a g o l a ml
    if (base_unit == "kg" and target_unit == "g") or (base_unit == "l" and target_unit == "ml"):
        return base_price / 1000
    # g a kg o ml a l
    if (base_unit == "g" and target_unit == "kg") or (base_unit == "ml" and target_unit == "l"):
        return base_price * 1000
    return base_price

# ==========================================
# 4. FLUJOS DE TRABAJO (FLOWS)
# ==========================================


def ingredient_module():
    while True:
        clear()
        print("═══════════════════════════════════════════════════")
        print("              Gestión de ingredientes              ")
        print("═══════════════════════════════════════════════════")
        print("1. Agregar\n2. Ver lista\n3. Volver")
        opt = input("\nSeleccione: ")
        
        if opt == "1":
            name = input("Nombre: ")
            unit = input("Unidad base (kg/g/l/ml/unidad): ")
            price = val_float("Precio unitario base: ")
            
            data = load_data("ingredients.json")
            new_id = 1 if not data else data[-1]['id'] + 1
            data.append({"id": new_id, "name": name, "base_unit": unit, "unit_price": price})
            save_data(data, "ingredients.json")
            input("\n¡Ingrediente guardado! Enter para continuar...")
        
        elif opt == "2":
            data = load_data("ingredients.json")
            print(f"\n{'ID':<5} {'Nombre':<15} {'Unidad':<10} {'Precio':<10}")
            for i in data:
                print(f"{i['id']:<5} {i['name']:<15} {i['base_unit']:<10} {i['unit_price']:<10}")
            input("\nEnter para continuar...")
        
        elif opt == "3": break

def recipe_module():
    while True:
        clear()
        print("═══════════════════════════════════════════════════")
        print("                Gestión de recetas                 ")
        print("═══════════════════════════════════════════════════")
        print("1. Crear receta\n2. Asociar ingrediente\n3. Ver costos\n4. Volver")
        opt = input("\nSeleccione: ")

        if opt == "1":
            name = input("Nombre de la receta: ")
            cat = input("Categoría: ")
            por = val_int("Porciones: ")
            desc = input("Descripción: ")
            
            recipes = load_data("recipes.json")
            new_id = 1 if not recipes else recipes[-1]['id'] + 1
            recipes.append({
                "id": new_id, "name": name, "category": cat, "portions": por,
                "description": desc, "ingredients": [], "total_cost": 0
            })
            save_data(recipes, "recipes.json")
            input("\nReceta creada. Enter...")

        elif opt == "2":
            recipes = load_data("recipes.json")
            ings = load_data("ingredients.json")
            
            if not recipes or not ings:
                input("Error: Debe tener recetas e ingredientes creados primero."); continue
            
            print("\n--- Recetas ---")
            for r in recipes: print(f"{r['id']}: {r['name']}")
            r_id = val_int("ID de Receta: ")
            
            print("\n--- Ingredientes ---")
            for i in ings: print(f"{i['id']}: {i['name']} ({i['base_unit']})")
            i_id = val_int("ID de Ingrediente: ")
            
            target_ing = next((i for i in ings if i['id'] == i_id), None)
            if target_ing:
                qty = val_float("Cantidad: ")
                unit = input("Unidad de medida: ")
                suggested = get_price_suggestion(target_ing['base_unit'], target_ing['unit_price'], unit)
                print(f"Precio sugerido: {suggested}")
                final_price = val_float("Precio a usar (0 para sugerido): ")
                if final_price == 0: final_price = suggested
                
                for r in recipes:
                    if r['id'] == r_id:
                        r['ingredients'].append({
                            "id": i_id, "name": target_ing['name'], "qty": qty, 
                            "unit": unit, "price": final_price, "subtotal": qty * final_price
                        })
                        r['total_cost'] = sum(item['subtotal'] for item in r['ingredients'])
                        break
                save_data(recipes, "recipes.json")
                input("\nAsociación exitosa. Enter...")

        elif opt == "3":
            recipes = load_data("recipes.json")
            print(f"\n{'ID':<5} {'Receta':<15} {'Total':<10} {'Por Porción':<10}")
            for r in recipes:
                per_p = r['total_cost'] / r['portions'] if r['portions'] > 0 else 0
                print(f"{r['id']:<5} {r['name']:<15} {r['total_cost']:<10.2f} {per_p:<10.2f}")
            input("\nEnter para continuar...")

        elif opt == "4": break

# ==========================================
# 5. MENÚ PRINCIPAL
# ==========================================
def main():
    while True:
        clear()
        print("═══════════════════════════════════════════════════")
        print("       Gestor de Recetas para Cocina - ACME        ")
        print("═══════════════════════════════════════════════════")
        print("1. Gestión de recetas\n2. Gestión de ingredientes\n3. Salir")
        opt = input("\nSeleccione una opción: ")
        
        if opt == "1": recipe_module()
        elif opt == "2": ingredient_module()
        elif opt == "3": break

if __name__ == "__main__":
    main()