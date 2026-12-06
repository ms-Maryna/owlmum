# Nest Climate: safe temperature and humidity

Nest Climate is the OwlMum feature that checks the temperature and
humidity in the child's bedroom with the DHT22 sensor. To know when to
warn the parent, I looked for official advice on what these values
should be.

## Temperature

The HSE says that the room temperature where a baby sleeps should be
between 16 and 20 degrees Celsius (HSE, n.d.). This advice is written
for babies, but it is also a sensible guide for older children, so
OwlMum warns the parent when the room is colder than 16 or warmer than
20 degrees.

## Humidity

The US Environmental Protection Agency says that indoor relative
humidity should be kept below 60 percent, and ideally between 30 and
50 percent (EPA, n.d.). When the air stays damp for a long time, mould
can grow and dust mites do well, which is bad for children with
allergies or asthma. OwlMum warns the parent when the humidity is above
60 or below 30 percent.

## Warning limits

| Reading | Normal range | Warning |
|---|---|---|
| Temperature | 16 to 20 °C | below 16 or above 20 °C |
| Humidity | 30 to 60 % | below 30 or above 60 % |

## First test at home

When I first tested the DHT22 at home in October 2026, it showed 19.3
degrees and about 67 percent humidity. The temperature was within the
safe range, but the humidity was above the limit, so OwlMum would
already have shown a warning. This is a good example of why the
feature is useful.

## References

EPA (n.d.) Mold Course Chapter 2: Why and Where Mold Grows. United
States Environmental Protection Agency. Available at:
https://19january2025snapshot.epa.gov/mold/mold-course-chapter-2/index.html
(Accessed: 25 October 2026).

HSE (n.d.) Baby's sleep temperature. Health Service Executive.
Available at: https://www2.hse.ie/conditions/cot-death/babys-sleep-temperature
(Accessed: 25 October 2026).