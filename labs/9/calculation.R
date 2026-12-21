id <- c(23, 18, 30)
source <- c(18,30,23)
out <- data.frame(Cell = id, Position = match(id,source),
                  Intensity = c(7,4,9)[match(id,source)])
print(out)
write.csv(out, "calculation.csv", row.names = FALSE)
