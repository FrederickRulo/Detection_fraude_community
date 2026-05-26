CC      = gcc
CFLAGS  = -Wall -Wextra -O2 -std=c11
TARGET  = fraud_graph
SRCS    = main.c graph.c algorithms.c
OBJS    = $(SRCS:.c=.o)

all: $(TARGET)

$(TARGET): $(OBJS)
	$(CC) $(CFLAGS) -o $@ $^ -lm
	@echo "✅ Compilation réussie : ./$(TARGET)"

%.o: %.c graph.h
	$(CC) $(CFLAGS) -c $< -o $@

run: $(TARGET)
	./$(TARGET)

clean:
	rm -f $(OBJS) $(TARGET)
	@echo "🧹 Nettoyage effectué."

.PHONY: all run clean
