import json
import math

class CollectionRecord:
    def __init__(self, id, grp, mtrl, weight, week):
        self.id = id
        self.group = grp
        self.material = mtrl
        self.weight = weight
        self.week= week

    def show(self):
        print("ID:" , self.id)
        print("Group: " , self.group)
        print("Material: " , self.material)
        print("Weight: " , self.weight, "kg")
        print("Week: " , self.week)


# random helper tossed here because reasons
def _validate_wt(w):
    return w > 0 and math.isfinite(w)


class RecyclingTracker:
    def __init__(self):
        self.collections = []
        self.targets = {}

    def add(self, record):
        if self.find(record.id) is not None:
            return False
        self.collections.append(record)
        return True

    def find(self, ident):  # mixed naming style (ident instead of id)
        for r in self.collections:
            if r.id == ident:
                return r
        return None

    def edit(self, id, group, material, weight, week):
        recs = self.find(id)
        if recs is None:
            return False
        recs.group = group
        recs.material = material
        recs.weight = weight
        recs.week = week
        return True

    def delete(self, id):
        r = self.find(id)
        if r is None:
            return False
        self.collections.remove(r)
        return True

    def statistics(self, start, end):
        groups = {}
        materials = {}
        for r in self.collections:
            if start <= r.week <= end:
                if r.group not in groups:
                    groups[r.group] = 0
                if r.material not in materials:
                    materials[r.material] = 0
                groups[r.group] += r.weight
                materials[r.material] += r.weight
        return groups, materials

    def compare(self, week1, week2):
        res = {}  # employing 'res' shorthand instead of findings
        for r in self.collections:
            if r.group not in res:
                res[r.group] = [0, 0]
            if r.week == week1:
                res[r.group][0] += r.weight
            if r.week == week2:
                res[r.group][1] += r.weight
        for g in self.targets:
            if g not in res:
                res[g] = [0, 0]
        return res

    def save(self):
        data = {
            "collections": [],
            "targets": self.targets
        }
        for rec in self.collections:
            item = {
                "id": rec.id,
                "group": rec.group,
                "material": rec.material,
                "weight": rec.weight,
                "week": rec.week
            }
            data["collections"].append(item)
        with open("recycling.json", "w") as f:  # short variable name 'f'
            json.dump(data, f, indent=4)

    def load(self):
        try:
            with open("recycling.json", "r") as f:
                data = json.load(f)

            new_collections = []
            ids = []
            for item in data["collections"]:
                id = str(item["id"]).strip()
                group = str(item["group"]).strip()
                material = str(item["material"]).strip()
                weight = float(item["weight"])
                week = int(item["week"])

                if id == "" or group == "" or material == "":
                    return False
                if id in ids or weight <= 0:
                    return False
                if not math.isfinite(weight):
                    return False
                if week < 1 or week > 52:
                    return False

                record = CollectionRecord(id, group, material, weight, week)
                new_collections.append(record)
                ids.append(id)

            w_targets = {}
            for group, target in data["targets"].items():
                target = float(target)
                if group.strip() == "" or target <= 0:
                    return False
                if not math.isfinite(target):
                    return False
                w_targets[group] = target

            self.collections = new_collections
            self.targets = w_targets
            return True
##################################
        except Exception:
            return False


def get_weight():
    while True:
        try:
            w = float(input("Enter weight: "))
            if _validate_wt(w):
                return w
            print("Weight must be positive.")
        except ValueError:
            print("Invalid weight.")


def get_week():
    while True:
        try:
            week = int(input("Enter week (1-52): "))
            if week >= 1 and week <= 52:
                return week
            print("Week must be between 1 and 52.")
        except ValueError:
            print("Invalid week.")


def get_range():
    while True:
        print("Enter the week range:")
        start = get_week()
        end = get_week()
        if start <= end:
            return start, end
        print("End week must be after start week.")

###
def add_collection(tracker):
    id = input("Enter ID: ").strip()
    if id == "" or tracker.find(id) is not None:
        print("Invalid or existing ID.")
        return
    group = input("Enter group: ").strip()
    material = input("Enter material: ").strip()
    if group == "" or material == "":
        print("Group and material cannot be empty.")
        return
    weight = get_weight()
    week = get_week()
    record = CollectionRecord(id, group, material, weight, week)
    tracker.add(record)
    print("Collection added.")


def edit_collection(tracker):
    id = input("Enter ID: ").strip()
    record = tracker.find(id)
    if record is None:
        print("Collection not found.")
        return
    group = input("Enter new group: ").strip()
    material = input("Enter new material: ").strip()
    if group == "" or material == "":
        print("Invalid information.")
        return
    weight = get_weight()
    week = get_week()
    tracker.edit(id, group, material, weight, week)
    print("Collection updated.")


def delete_collection(tracker):
    id = input("Enter ID: ").strip()
    if tracker.delete(id):
        print("Collection deleted.")
    else:
        print("Collection not found.")


def search_collection(tracker):
    id = input("Enter ID: ").strip()
    record = tracker.find(id)
    if record is not None:
        record.show()
    else:
        print("Collection not found.")


def show_statistics(tracker):
    start, end = get_range()
    groups, materials = tracker.statistics(start, end)
    print("\nTOTALS BY GROUP")
    if len(groups) == 0:
        print("No collections found.")
    else:
        sorted_groups = sorted(groups, key=groups.get, reverse=True)
        for group in sorted_groups:
            print(group, ":", groups[group], "kg")
        highest = max(groups.values())
        print("\nHighest group(s):")
        for group in groups:
            if groups[group] == highest:
                print(group)
    print("\nTOTALS BY MATERIAL")
    for material in materials:
        print(material, ":", materials[material], "kg")


def set_target(tracker):
    group = input("Enter group name: ").strip()
    if group == "":
        print("Group name cannot be empty.")
        return
    target = get_weight()
    tracker.targets[group] = target
    print("Target saved.")


def show_targets(tracker):
    start, end = get_range()
    groups, materials = tracker.statistics(start, end)
    if len(tracker.targets) == 0:
        print("No targets defined.")
        return
    print("\nGROUP PROGRESS")
    for group in tracker.targets:
        target = tracker.targets[group]
        total = groups.get(group, 0)
        percentage = total / target * 100
        remaining = target - total
        if remaining < 0:
            remaining = 0
        print("\nGroup:", group)
        print("Collected:", total, "kg")
        print("Progress:", round(percentage, 2), "%")
        print("Remaining:", remaining, "kg")


def weekly_comparison(tracker):
    print("First week:")
    week1 = get_week()
    print("Second week:")
    week2 = get_week()
    if week1 == week2:
        print("Choose two different weeks.")
        return
    results = tracker.compare(week1, week2)
    if len(results) == 0:
        print("No groups found.")
        return
    total_difference = 0
    print("\nWEEKLY COMPARISON")
    for group in results:
        first = results[group][0]
        second = results[group][1]
        difference = second - first
        total_difference += difference
        print("\nGroup:", group)
        print("Week", week1, ":", first, "kg")
        print("Week", week2, ":", second, "kg")
        print("Difference:", difference, "kg")
    print("\nOverall difference:", total_difference, "kg")


tracker = RecyclingTracker()

while True:
    print("\n===== RECYCLING TRACKER =====")
    print("1. Add collection")
    print("2. Edit collection")
    print("3. Delete collection")
    print("4. Search collection")
    print("5. Collection statistics")
    print("6. Set group target")
    print("7. Show group progress")
    print("8. Compare two weeks")
    print("9. Save data")
    print("10. Load data")
    print("11. Exit")

    choice = input("Choose an option: ")

    if choice == "1":
        add_collection(tracker)
    elif choice == "2":
        edit_collection(tracker)
    elif choice == "3":
        delete_collection(tracker)
    elif choice == "4":
        search_collection(tracker)
    elif choice == "5":
        show_statistics(tracker)
    elif choice == "6":
        set_target(tracker)
    elif choice == "7":
        show_targets(tracker)
    elif choice == "8":
        weekly_comparison(tracker)
    elif choice == "9":
        try:
            tracker.save()
            print("Data saved successfully.")
        except Exception:
            print("Error saving data.")
    elif choice == "10":
        if tracker.load():
            print("Data loaded successfully.")
        else:
            print("File not found or invalid data.")
    elif choice == "11":
        print("Goodbye!")
        break
    else:
        print("Invalid choice. Try again.")
