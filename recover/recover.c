#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdbool.h>

#define BLOCK_SIZE 512

int main(int argc, char *argv[])
{
if (argc != 2)
{
    printf("Usage: ./recover FILE\n");
    return 1;
}

FILE *input = fopen(argv[1], "r");
if (input == NULL)
{
    printf("could not open file %s. \n", argv[1]);
    return 1;
}

uint8_t buffer[BLOCK_SIZE];
FILE *output = NULL;
int file_count = 0;
char filename[8];

while (fread(buffer, sizeof(uint8_t), BLOCK_SIZE, input))
{
    bool is_jpeg = buffer[0] == 0xff &&
                   buffer[1] == 0xd8 &&
                   buffer[2] == 0xff &&
                   (buffer[3] & 0xf0) == 0xe0;

if (is_jpeg)
{
    if (output != NULL)
    {
        fclose(output);
    }

    sprintf(filename, "%03i.jpg", file_count);
    output = fopen(filename, "w");
    if (output == NULL)
    {
        printf("could not create file %s.\n", filename);
        fclose(input);
        return 1;
    }

    file_count++;
}

    if (output != NULL)
    {
    fwrite(buffer, sizeof(uint8_t), BLOCK_SIZE, output);
    }

}

if (output != NULL)
{
    fclose(output);
}
fclose(input);

printf("Recovered %d JPEG files successfully.\n", file_count);
return 0;
}

