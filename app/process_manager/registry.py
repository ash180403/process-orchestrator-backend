from multiprocessing import Process

# process_id -> multiprocessing.Process
process_registry: dict[str, Process] = {}
