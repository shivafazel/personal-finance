#include <cs50.h>
#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include <stdlib.h>

bool only_digits(char *s)
{
    for (int i = 0; i < strlen(s); i++)
    {
        if (!isdigit(s[i]))
        {
            return false;
        }
    }
    return true;
}

char rotate(char c, int key)
{
    if (isupper(c))
    {
        return (c - 'A' + key) % 26 + 'A';
    }

    else if (islower(c))
    {
        return (c - 'a' + key) % 26 + 'a';
    }

    else
    {
        return c;
    }
}


int main(int argc, char *argv[])
{
    if (argc != 2 || !only_digits(argv[1]))
    {
        printf("Usage:  ./caesar key\n");
        return 1;
    }


int key = atoi(argv[1]);

string plaintext = get_string("plaintext:  ");

printf("ciphertext: ");

for (int i = 0; i < strlen(plaintext); i++)
{
    printf("%c", rotate(plaintext[i], key));
}
 printf("\n");
 return 0;
}
