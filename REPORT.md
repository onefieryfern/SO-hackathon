- Which IPC mechanism makes the most system calls? Why?

The sockets (**unix** and **net**) make the most system calls, having to go
through the kernel to copy data in and out. They make roughly the
same amount of syscalls. **Shm** (shared memory) makes less syscalls,
because the memory is already shared between them.

- Why does the `shm` variant behave differently from the socket ones?

**Shm** behaves differently because of what we said earlier. It does
not need to go into the kernel to get the data, so the
data transfer behaves differently and thus produces a different
number of syscals.

- How does the histogram change between `cpu-intensive` and `io-intensive`?

**cpu-intensive**: uses 100% CPU but zero syscalls for beginning of observation.

**io-intensive**: has constant syscall activity, 1000+ per second, mostly fast
but with a few slow ones (around a few milliseconds).

- Issues

We noticed the market-data producers and consumers were too fast for our
observers to attach to them and gather any data.

- AI usage notes

LLMs were used to better understand the concepts we had to implement, while the
implementation itself was written by us.

## Bonus 1: Latency percentiles (P50 / P95 / P99)

For every interval, the observer reports the 50%,
95% and 99% syscall duration, computed in userspace
from the 5-bucket histogram of that same interval.

AI was used here to understand the idea of percentiles, to know which ones to
show and for print formatting.

## Bonus 2: Plot script

Reads results/\*.json files from the command line, ignores lines
without histogram data, and writes one bar-chart PNG per sample into a folder
named after the input file without the extension. All charts share
the same y-axis for better visualisation.
The tools are in the analysis folder, run ./gen_histograms.sh

The idea for how the charts should look was thought by us, the code was created
using AI as we were not very familiar with plotting in Python.
