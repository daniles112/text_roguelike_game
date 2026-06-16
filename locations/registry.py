




class Registry:
    def __init__(self, name):
        self.name = name
        self._items = {}

    def register(self, key = None):
        """Декоратор для регистрации"""
        def decorator(obj):
            # Определяем ключ
            registry_key = key or getattr(obj, 'key', None) or getattr(obj, 'uid', None)
            
            if not registry_key:
                registry_key = obj.__name__.lower() if hasattr(obj, '__name__') else str(obj)
            
            if registry_key in self._items:
                print(f"Предупреждение: {registry_key} уже зарегистрирован в {self.name}")
            
            self._items[registry_key] = obj
            print(f"Зарегистрировано в {self.name}: {registry_key}")

            return obj
        
        return decorator


    def get(self, key: str):
        return self._items.get(key, self._items.get("default"))
        

    def all(self):
        return self._items


    def keys(self):
        return list(self._items.keys())


# ==================== ГЛОБАЛЬНЫЕ РЕЕСТРЫ ====================

LOCATION_TYPES = Registry("LOCATION_TYPES")
OBJECTS = Registry("OBJECTS")
EVENTS = Registry("EVENTS")
BIOMES = Registry("BIOMES")