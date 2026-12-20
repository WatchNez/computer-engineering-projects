/*
 * A portable, AI-assisted experiment based on the solar voltage monitor.
 * The inputs are simulated supply readings in millivolts. This checks the
 * switching rule independently of the ADC, the display and the board.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

enum reference { LOW_MV = 1200, HIGH_MV = 2000 };

static enum reference choose_reference(enum reference previous, uint16_t supply_mv)
{
    if (supply_mv >= 2300) return HIGH_MV;
    if (supply_mv <= 2100) return LOW_MV;
    return previous;
}

int main(void)
{
    static const struct {
        uint16_t supply_mv;
        enum reference expected;
    } readings[] = {
        {2000, LOW_MV},  {2200, LOW_MV},  {2195, LOW_MV},  {2205, LOW_MV},
        {2299, LOW_MV},  {2300, HIGH_MV}, {2200, HIGH_MV}, {2195, HIGH_MV},
        {2205, HIGH_MV}, {2101, HIGH_MV}, {2100, LOW_MV},  {2200, LOW_MV}
    };
    enum reference active = LOW_MV;
    unsigned changes = 0;
    unsigned single_changes = 0;
    enum reference single = LOW_MV;
    const size_t count = sizeof readings / sizeof readings[0];

    puts("supply (mV)  single threshold  two thresholds");
    for (size_t i = 0; i < count; ++i) {
        uint16_t mv = readings[i].supply_mv;
        enum reference next = choose_reference(active, mv);
        enum reference next_single = mv >= 2200 ? HIGH_MV : LOW_MV;

        if (next != readings[i].expected) {
            fprintf(stderr, "Sample %zu at %u mV gave %d mV, expected %d mV\n",
                    i + 1, (unsigned)mv, (int)next, (int)readings[i].expected);
            return EXIT_FAILURE;
        }
        changes += active != next;
        single_changes += single != next_single;
        active = next;
        single = next_single;
        printf("%11u %17d %15d\n", (unsigned)mv, (int)single, (int)active);
    }
    printf("Changes with one threshold = %u, with two = %u\n",
           single_changes, changes);
    return changes == 2 && single_changes == 7 ? EXIT_SUCCESS : EXIT_FAILURE;
}
