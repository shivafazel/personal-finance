#include <cs50.h>
#include <stdio.h>

int main(void)
{

   int cents;

do
{
    cents = get_int("Change owed: ");
}
while (cents < 0);

 int coins = 0;


// tedad seke hay 25 cent
coins += cents / 25;
cents %= 25;

// tedad seke hay 10 cent
coins += cents / 10;
cents %= 10;

// tedad seke hay 5 cent
coins += cents / 5;
cents %= 5;

coins += cents;

printf("%i\n", coins);

}
