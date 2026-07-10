



class ItemRegistry:
    def __init__(self, name):
        self.name = name
        self._items = {}
        self._item_by_id = {}
        self.next_id = 0


    def register(self, key):

        def decorator(template): 
            
            self._items[key] = template
            self._item_by_id[self.next_id] = template

            template.key = key

            print(f"Предмет зарегистрирован: {key}, ID: {self.next_id}")

            self.next_id += 1

            return template
        
        return decorator


    def get(self, key: str):
        item = self._items.get(key) 

        if item is None:
            return f"ОШИБКА: предмет {key} не найден"

        return item
    

    def get_by_id(self, id: int):
        item = self._items.get(id)

        if item is None:
            return f"ОШИБКА: предмет id-{id} не найден"

        return item
        

    def all(self):
        return self._items


    def keys(self):
        return list(self._items.keys())



# ==================== ГЛОБАЛЬНЫЕ РЕЕСТРЫ ====================

ITEMS = ItemRegistry("ITEMS")
