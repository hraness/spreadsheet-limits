/* Stream a single worksheet XML part. Output only its last populated row and column.
 * A cached scalar, formula or inline text is a value. Formatting alone is ignored. */
#include <expat.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    int row, col, max_row, max_col, in_cell, in_value, value;
} Extent;

static const char *local(const char *name) {
    const char *colon = strrchr(name, ':');
    return colon ? colon + 1 : name;
}

static void start(void *data, const char *name, const char **attrs) {
    Extent *s = data;
    name = local(name);
    if (!strcmp(name, "c")) {
        s->in_cell = 1; s->value = 0; s->row = 0; s->col = 0;
        for (; *attrs; attrs += 2) {
            if (strcmp(attrs[0], "r")) continue;
            const char *p = attrs[1];
            while (*p >= 'A' && *p <= 'Z') s->col = s->col * 26 + *p++ - 'A' + 1;
            s->row = atoi(p);
        }
    } else if (s->in_cell) {
        if (!strcmp(name, "v") || !strcmp(name, "t")) s->in_value = 1;
        if (!strcmp(name, "f")) s->value = 1;
    }
}

static void end(void *data, const char *name) {
    Extent *s = data;
    name = local(name);
    if (!strcmp(name, "v") || !strcmp(name, "t")) s->in_value = 0;
    if (!strcmp(name, "c")) {
        if (s->value && s->row > s->max_row) s->max_row = s->row;
        if (s->value && s->col > s->max_col) s->max_col = s->col;
        s->in_cell = 0;
    }
}

static void chars(void *data, const char *text, int length) {
    Extent *s = data;
    if (s->in_value && length) s->value = 1;
    (void)text;
}

int main(void) {
    Extent ext = {0};
    char buffer[65536];
    size_t n;
    XML_Parser parser = XML_ParserCreate(NULL);
    if (!parser) return 1;
    XML_SetUserData(parser, &ext);
    XML_SetElementHandler(parser, start, end);
    XML_SetCharacterDataHandler(parser, chars);
    do {
        n = fread(buffer, 1, sizeof(buffer), stdin);
        if (ferror(stdin) || XML_Parse(parser, buffer, (int)n, n < sizeof(buffer)) == XML_STATUS_ERROR) {
            fprintf(stderr, "Worksheet XML read failed at line %lu\n", (unsigned long)XML_GetCurrentLineNumber(parser));
            XML_ParserFree(parser);
            return 1;
        }
    } while (n == sizeof(buffer));
    XML_ParserFree(parser);
    printf("%d\t%d\n", ext.max_row, ext.max_col);
    return 0;
}
