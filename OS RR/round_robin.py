import os

RESET    = "\033[0m"
BOLD     = "\033[1m"
GREEN    = "\033[32m"
YELLOW   = "\033[33m"
RED      = "\033[31m"
CYAN     = "\033[36m"
WHITE    = "\033[97m"

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def draw_table(requests_done, frame_history, pf_history, num_frames):
    col_count = len(requests_done)
    if col_count == 0:
        return

    sep = "+----------+" + ("----+" * col_count)
    hdr = "|          | " + " | ".join(f"{r:^2}" for r in requests_done) + " |"

    print(sep)
    print(hdr)
    print(sep)

    for f_idx in range(num_frames):
        row_parts = []
        for t in range(col_count):
            val = frame_history[t][f_idx]
            if val is None:
                row_parts.append("   ")
            else:
                row_parts.append(f" {val} ")
        print(f"| Frame {f_idx+1}  |" + "|".join(row_parts) + "|")

    pf_vals = ["*" if fault else " " for fault in pf_history]
    print(f"|    PF    | " + " | ".join(pf_vals) + " |")
    print(sep)


def main():
    clear_screen()
    print(f"{BOLD}{CYAN}FL-M5: ACT4 - Round Robin Scheduling{RESET}")
    print("Palacios, Ryan Paul J.\n")

    while True:
        try:
            num_processes = int(input("Enter number of processes: "))
            if num_processes < 1:
                print(f"{RED}Error: Must have at least 1 process.{RESET}")
                continue
            break
        except ValueError:
            print(f"{RED}Error: Please enter a valid integer.{RESET}")

    while True:
        try:
            time_slice = int(input("Enter time slice (quantum): "))
            if time_slice < 1:
                print(f"{RED}Error: Time slice must be at least 1.{RESET}")
                continue
            break
        except ValueError:
            print(f"{RED}Error: Please enter a valid integer.{RESET}")

    processes = []
    print()
    for i in range(num_processes):
        pname = f"P{i + 1}"
        while True:
            try:
                at = int(input(f"  {pname} - Arrival Time : "))
                if at < 0:
                    print(f"{RED}  Error: Arrival time cannot be negative.{RESET}")
                    continue
                break
            except ValueError:
                print(f"{RED}  Error: Please enter a valid integer.{RESET}")
        while True:
            try:
                bt = int(input(f"  {pname} - Burst Time   : "))
                if bt < 1:
                    print(f"{RED}  Error: Burst time must be at least 1.{RESET}")
                    continue
                break
            except ValueError:
                print(f"{RED}  Error: Please enter a valid integer.{RESET}")
        processes.append({'name': pname, 'arrival': at, 'burst': bt})

    num_frames = num_processes
    n          = len(processes)

    remaining      = [p['burst'] for p in processes]
    completion     = [0] * n
    entered        = [False] * n
    queue          = []
    time           = 0

    current_frames = [None] * num_frames
    frame_history  = []
    pf_history     = []
    requests_done  = []
    completion_row = []

    iterations = 0

    while any(r > 0 for r in remaining):
        iterations += 1
        if iterations > 100000:
            break

        for i in range(n):
            if not entered[i] and processes[i]['arrival'] <= time:
                queue.append(i)
                entered[i] = True

        if not queue:
            time += 1
            continue

        idx    = queue.pop(0)
        exec_t = min(time_slice, remaining[idx])
        time  += exec_t
        remaining[idx] -= exec_t

        for i in range(n):
            if not entered[i] and processes[i]['arrival'] <= time:
                queue.append(i)
                entered[i] = True

        slot       = idx % num_frames
        is_new     = (current_frames[slot] != processes[idx]['name'])
        current_frames[slot] = processes[idx]['name']

        requests_done.append(processes[idx]['name'])
        frame_history.append(list(current_frames))
        pf_history.append(is_new)

        if remaining[idx] == 0:
            completion[idx] = time
            completion_row.append(time)
        else:
            completion_row.append(None)
            queue.append(idx)

        is_last = not any(r > 0 for r in remaining)

        clear_screen()
        print(f"{BOLD}{CYAN}FL-M5: ACT4 - Round Robin Scheduling{RESET}")
        print("Palacios, Ryan Paul J.\n")

        print("Process List")
        for j, p in enumerate(processes):
            print(f"  P{j+1}: Arrival={p['arrival']}  Burst={p['burst']}")
        print()

        draw_table(requests_done, frame_history, pf_history, num_frames)

        if not is_last:
            input("\nPress enter to continue...")

    turnaround = [completion[i] - processes[i]['arrival'] for i in range(n)]
    waiting    = [turnaround[i] - processes[i]['burst']   for i in range(n)]
    avg_tat    = sum(turnaround) / n
    avg_wt     = sum(waiting)    / n

    print()
    col = 14
    sep_r = "+" + "-" * col + ("+" + "-" * col) * 5 + "+"
    def hdr(s): return f"|{s:^{col}}"
    def val(v): return f"|{str(v):^{col}}"

    print(sep_r)
    print(hdr("Process") + hdr("Arrival") + hdr("Burst") +
          hdr("Completion") + hdr("Turnaround") + hdr("Waiting") + "|")
    print(sep_r)
    for i, p in enumerate(processes):
        print(val(p['name']) + val(p['arrival']) + val(p['burst']) +
              val(completion[i]) + val(turnaround[i]) + val(waiting[i]) + "|")
    print(sep_r)
    print(f"|{'Average':^{col}}|{' ' * col}|{' ' * col}|{' ' * col}|"
          f"{avg_tat:^{col}.2f}|{avg_wt:^{col}.2f}|")
    print(sep_r)

    print(f"\n{GREEN}Average Turnaround Time : {avg_tat:.2f}{RESET}")
    print(f"{GREEN}Average Waiting Time    : {avg_wt:.2f}{RESET}")


if __name__ == "__main__":
    main()
