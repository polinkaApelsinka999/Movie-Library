import json
import os
from tkinter import *
from tkinter import ttk, messagebox

class MovieLibrary:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Library - Личная кинотека")
        self.root.geometry("850x500")

        # Загрузка данных
        self.data_file = "movies.json"
        self.movies = self.load_data()

        # Создание интерфейса
        self.create_form()
        self.create_table()
        self.create_filters()

        # Отображение данных
        self.refresh_table()

    # ========== РАБОТА С JSON ==========
    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []

    def save_data(self):
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.movies, f, indent=2, ensure_ascii=False)

    # ========== ФОРМА ДОБАВЛЕНИЯ ==========
    def create_form(self):
        frame = LabelFrame(self.root, text="Добавить фильм", padx=10, pady=10)
        frame.pack(fill="x", padx=10, pady=5)

        # Поля ввода
        Label(frame, text="Название:").grid(row=0, column=0, sticky="w", padx=5)
        self.title_entry = Entry(frame, width=30)
        self.title_entry.grid(row=0, column=1, padx=5, pady=5)

        Label(frame, text="Жанр:").grid(row=1, column=0, sticky="w", padx=5)
        self.genre_entry = Entry(frame, width=30)
        self.genre_entry.grid(row=1, column=1, padx=5, pady=5)

        Label(frame, text="Год выпуска:").grid(row=2, column=0, sticky="w", padx=5)
        self.year_entry = Entry(frame, width=30)
        self.year_entry.grid(row=2, column=1, padx=5, pady=5)

        Label(frame, text="Рейтинг (0-10):").grid(row=3, column=0, sticky="w", padx=5)
        self.rating_entry = Entry(frame, width=30)
        self.rating_entry.grid(row=3, column=1, padx=5, pady=5)

        Button(frame, text="Добавить фильм", command=self.add_movie,
               bg="lightgreen", font=("Arial", 10, "bold")).grid(row=4, column=0, columnspan=2, pady=10)

    def add_movie(self):
        title = self.title_entry.get().strip()
        genre = self.genre_entry.get().strip()
        year = self.year_entry.get().strip()
        rating = self.rating_entry.get().strip()

        # Валидация
        if not title or not genre:
            messagebox.showerror("Ошибка", "Название и жанр обязательны!")
            return

        try:
            year_int = int(year)
            if year_int < 1888 or year_int > 2026:
                messagebox.showerror("Ошибка", "Год должен быть от 1888 до 2026")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Год должен быть числом!")
            return

        try:
            rating_float = float(rating)
            if rating_float < 0 or rating_float > 10:
                messagebox.showerror("Ошибка", "Рейтинг должен быть от 0 до 10")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Рейтинг должен быть числом!")
            return

        # Добавление фильма
        movie = {
            "title": title,
            "genre": genre,
            "year": year_int,
            "rating": rating_float
        }

        self.movies.append(movie)
        self.save_data()
        self.refresh_table()

        # Очистка полей
        self.title_entry.delete(0, END)
        self.genre_entry.delete(0, END)
        self.year_entry.delete(0, END)
        self.rating_entry.delete(0, END)

        messagebox.showinfo("Успех", f"Фильм '{title}' добавлен!")

    # ========== ТАБЛИЦА ==========
    def create_table(self):
        self.tree_frame = Frame(self.root)
        self.tree_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("Название", "Жанр", "Год", "Рейтинг")
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show="headings", height=15)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=180)

        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def refresh_table(self, movies_to_show=None):
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)

        if movies_to_show is None:
            movies_to_show = self.movies

        for movie in movies_to_show:
            self.tree.insert("", "end", values=(
                movie["title"],
                movie["genre"],
                movie["year"],
                movie["rating"]
            ))

    # ========== ФИЛЬТРАЦИЯ ==========
    def create_filters(self):
        frame = LabelFrame(self.root, text="Фильтрация", padx=10, pady=10)
        frame.pack(fill="x", padx=10, pady=5)

        Label(frame, text="Фильтр по жанру:").grid(row=0, column=0, padx=5)
        self.filter_genre = Entry(frame, width=20)
        self.filter_genre.grid(row=0, column=1, padx=5)

        Label(frame, text="Фильтр по году:").grid(row=0, column=2, padx=5)
        self.filter_year = Entry(frame, width=10)
        self.filter_year.grid(row=0, column=3, padx=5)

        Button(frame, text="Применить фильтр", command=self.apply_filter,
               bg="lightblue").grid(row=0, column=4, padx=5)
        Button(frame, text="Сбросить фильтр", command=self.reset_filter,
               bg="lightgray").grid(row=0, column=5, padx=5)

    def apply_filter(self):
        genre_filter = self.filter_genre.get().strip().lower()
        year_filter = self.filter_year.get().strip()

        filtered = []
        for movie in self.movies:
            # Фильтр по жанру (частичное совпадение)
            if genre_filter and genre_filter not in movie["genre"].lower():
                continue

            # Фильтр по году (точное совпадение)
            if year_filter:
                try:
                    if movie["year"] != int(year_filter):
                        continue
                except:
                    continue

            filtered.append(movie)

        self.refresh_table(filtered)

        if filtered:
            messagebox.showinfo("Фильтр", f"Найдено фильмов: {len(filtered)}")
        else:
            messagebox.showwarning("Фильтр", "Фильмы не найдены!")

    def reset_filter(self):
        self.filter_genre.delete(0, END)
        self.filter_year.delete(0, END)
        self.refresh_table()
        messagebox.showinfo("Фильтр", "Фильтр сброшен")

# ========== ЗАПУСК ==========
if __name__ == "__main__":
    root = Tk()
    app = MovieLibrary(root)
    root.mainloop()
