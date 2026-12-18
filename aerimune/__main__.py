"""Run a demo scenario: python -m aerimune"""

from .system import Building


def main() -> None:
    b = Building(seed=7)
    for name in ["Classroom 101", "Classroom 102", "Library", "Nurse office"]:
        b.add_room(name)

    b.run(5)
    b.dust_spike("Library")              # false alarm test
    b.run(3)
    b.set_level("Classroom 101", 60)     # simulated outbreak
    b.run(6)
    b.device_tries_to_join("rogue-77")   # unknown device
    b.tamper_firmware("Nurse office")    # tampered software
    b.run(3)
    b.restore_firmware("Nurse office")
    b.run(25)

    print("Aerimune simulation (all data simulated)\n")
    for e in b.log:
        print(f"t={e.tick:>3}  {e.level:<9}  {e.room:<14}  {e.message}")
    print("\nFinal status:")
    for s in b.status():
        print(s)


if __name__ == "__main__":
    main()
