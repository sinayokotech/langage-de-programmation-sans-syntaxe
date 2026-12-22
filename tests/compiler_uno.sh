#!/bin/bash
# Compile un programme PARLE pour Arduino Uno (ATmega328P) avec avr-gcc
# et le core Arduino officiel, sans arduino-cli. Usage : compiler_uno.sh prog.parle CORE_DIR
set -e
PROG=$1; CORE=$2; ICI=$(cd "$(dirname "$0")/.." && pwd)
B=$(mktemp -d)
FL="-mmcu=atmega328p -DF_CPU=16000000L -DARDUINO=10819 -DARDUINO_AVR_UNO -DARDUINO_ARCH_AVR -Os -ffunction-sections -fdata-sections -I$CORE/cores/arduino -I$CORE/variants/standard"
PYTHONPATH="$ICI" python3 -m parle traduire "$PROG" --cible carte > $B/prog.cpp
for f in $CORE/cores/arduino/*.c; do avr-gcc $FL -c $f -o $B/$(basename $f).o; done
for f in $CORE/cores/arduino/*.cpp; do avr-g++ $FL -std=gnu++11 -fno-exceptions -fno-threadsafe-statics -c $f -o $B/$(basename $f).o; done
avr-gcc $FL -x assembler-with-cpp -c $CORE/cores/arduino/wiring_pulse.S -o $B/wp.o
avr-g++ $FL -std=gnu++11 -fno-exceptions -fno-threadsafe-statics -Wall -c $B/prog.cpp -o $B/prog.o
avr-gcc -mmcu=atmega328p -Os -Wl,--gc-sections $B/*.o -o $B/prog.elf -lm
avr-objcopy -O ihex -R .eeprom $B/prog.elf "${PROG%.parle}.hex"
# les binutils récents n'ont plus « -C » : on calcule alors la taille nous-mêmes
if avr-size --mcu=atmega328p -C $B/prog.elf > $B/taille.txt 2>/dev/null; then
  grep -E "Program|Data" $B/taille.txt
else
  avr-size $B/prog.elf | awk 'NR==2 {printf "Program: %6d bytes (%.1f%% Full)\nData:    %6d bytes (%.1f%% Full)\n", $1+$2, ($1+$2)*100/32768, $2+$3, ($2+$3)*100/2048}'
fi
rm -rf $B
