"""A simple air-standard Otto cycle calculator."""

GAMMA = 1.4
R_AIR = 0.287  # kJ/(kg K)
CV = R_AIR / (GAMMA - 1)


def ask_float(prompt, default, minimum=0):
    """Read a positive number, using the default when the input is blank."""
    while True:
        answer = input(f"{prompt} [{default}]: ").strip()
        if not answer:
            return default
        try:
            value = float(answer)
            if value > minimum:
                return value
        except ValueError:
            pass
        print(f"Please enter a number greater than {minimum}.")


def main():
    print("Otto Cycle Simulator (air-standard assumptions)")
    ratio = ask_float("Compression ratio", 8.0, minimum=1)
    p1 = ask_float("Initial pressure (kPa)", 100.0)
    t1 = ask_float("Initial temperature (K)", 300.0)
    q_in = ask_float("Heat added (kJ/kg)", 800.0)

    volume_ratio = ratio ** (GAMMA - 1)
    v1 = R_AIR * t1 / p1
    v2 = v1 / ratio
    t2 = t1 * volume_ratio
    p2 = p1 * ratio**GAMMA

    t3 = t2 + q_in / CV
    p3 = p2 * t3 / t2
    v3 = v2

    t4 = t3 / volume_ratio
    p4 = p3 / ratio**GAMMA
    v4 = v1

    q_out = CV * (t4 - t1)
    net_work = q_in - q_out
    efficiency = net_work / q_in * 100

    print("\nState properties (specific volume)")
    print(f"{'State':<8}{'Pressure (kPa)':>18}{'Volume (m^3/kg)':>20}{'Temperature (K)':>20}")
    for state, pressure, volume, temperature in (
        (1, p1, v1, t1),
        (2, p2, v2, t2),
        (3, p3, v3, t3),
        (4, p4, v4, t4),
    ):
        print(f"{state:<8}{pressure:>18.2f}{volume:>20.5f}{temperature:>20.2f}")

    print("\nCycle summary")
    print(f"Heat added:       {q_in:.2f} kJ/kg")
    print(f"Heat rejected:    {q_out:.2f} kJ/kg")
    print(f"Net work:         {net_work:.2f} kJ/kg")
    print(f"Thermal efficiency: {efficiency:.2f}%")


if __name__ == "__main__":
    main()
