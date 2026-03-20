import pandas as pd
import matplotlib.pyplot as plt

class Instrument:
    def __init__(self):
        self.dates : list = []
        self.values_of_close : list[float] = []

    def read(self, file_name : str) -> None:
        df = pd.read_csv(file_name, parse_dates=["Data"])
        self.dates : list = df["Data"].tolist()
        self.values_of_close : list[float] = df["Zamkniecie"].tolist()

    def plot(self) -> None:
        plt.figure(figsize=(10, 5))
        plt.plot(self.dates, self.values_of_close, linestyle='-', color='b', label="Zamknięcie")
        plt.xlabel("Data")
        plt.ylabel("Cena zamknięcia")
        plt.title("PKN Orlen - Ceny zamknięcia")
        plt.legend()
        plt.grid()
        plt.xticks(rotation=45)
        plt.savefig("wykres_notowan.png")

def EMA(x: list[float], period: int) -> list[float]:
    alpha = 2 / (period + 1)
    ema = [x[0]]
    for i in range(1, len(x)):
        ema.append(alpha * x[i] + (1 - alpha) * ema[i - 1])
    return ema

class Analyzer:
    def __init__(self, instrument : Instrument, low_period : int, high_period : int, signal_period : int):
        self.instrument : Instrument = instrument
        self.low_period : int = low_period
        self.high_period : int = high_period
        self.signal_period : int = signal_period

        self.macd : list[float] = self.__macd()
        self.signal : list[float] = self.__signal()
        self.cross_from_bottom, self.cross_from_top = self.__crossovers()

    def __macd(self):
        ema_low : list[float] = EMA(self.instrument.values_of_close, self.low_period)
        ema_high : list[float] = EMA(self.instrument.values_of_close, self.high_period)

        print(pd.Series(self.instrument.values_of_close).ewm(span=self.low_period, adjust=False).mean().tolist() == ema_low)
        print(pd.Series(self.instrument.values_of_close).ewm(span=self.high_period, adjust=False).mean().tolist() == ema_high)

        return [e_low - e_high for e_low, e_high in zip(ema_low, ema_high)]
    
    def __signal(self) -> list[float]:
        result : list[float] = EMA(self.macd, self.signal_period)
        print(pd.Series(self.macd).ewm(span=self.signal_period, adjust=False).mean().tolist() == result)
        return result
    
    def __crossovers(self) -> tuple[list[int], list[int]]:
        cross_from_bottom = []
        cross_from_top = []
        for i in range(1, len(self.macd)):
            if self.macd[i - 1] < self.signal[i - 1] and self.signal[i] < self.macd[i]:
                cross_from_bottom.append(i)
            elif self.signal[i - 1] < self.macd[i - 1] and self.macd[i] < self.signal[i]:
                cross_from_top.append(i)
        return cross_from_bottom, cross_from_top
    
    def plot_macd(self) -> None:
        plt.figure(figsize=(10, 5))
        plt.plot(self.instrument.dates, self.macd, linestyle='-', color='b', label="MACD")
        plt.xlabel("Data")
        plt.ylabel("MACD")
        plt.title("MACD")
        plt.legend()
        plt.grid()
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig("macd.png")

    def plot_signal(self) -> None:
        plt.figure(figsize=(10, 5))

        plt.plot(self.instrument.dates, self.signal, linestyle='-', color='r', label="SIGNAL")
    
        plt.xlabel("Data")
        plt.ylabel("Signal")
        plt.title("Linia sygnału")
        plt.legend()
        plt.grid()
        plt.xticks(rotation=45)

        plt.tight_layout()
        plt.savefig("signal.png")
    
    def plot_macd_signal(self) -> None:
        plt.figure(figsize=(10, 5))

        plt.plot(self.instrument.dates, self.macd, linestyle='-', color='b', label="MACD")
        plt.plot(self.instrument.dates, self.signal, linestyle='-', color='r', label="SIGNAL")
    
        for crossover in self.cross_from_bottom:
            plt.plot(self.instrument.dates[crossover], self.macd[crossover], marker='o', color='g', label="KUPNO" if crossover == self.cross_from_bottom[0] else "")
    
        for crossover in self.cross_from_top:
            plt.plot(self.instrument.dates[crossover], self.macd[crossover], marker='o', color='r', label="SPRZEDAŻ" if crossover == self.cross_from_top[0] else "")
    
        plt.xlabel("Data")
        plt.ylabel("MACD")
        plt.title("MACD i Linia sygnału")
        plt.legend()
        plt.grid()
        plt.xticks(rotation=45)

        plt.tight_layout()
        plt.savefig("macd_signal.png")

    def plot_instrument(self) -> None:
        plt.figure(figsize=(10, 5))
        plt.plot(self.instrument.dates, self.instrument.values_of_close, linestyle='-', color='b', label="Zamknięcie")
        for crossover in self.cross_from_bottom:
            plt.plot(self.instrument.dates[crossover], self.instrument.values_of_close[crossover], marker='o', color='g', label="KUPNO" if crossover == self.cross_from_bottom[0] else "")
        for crossover in self.cross_from_top:
            plt.plot(self.instrument.dates[crossover], self.instrument.values_of_close[crossover], marker='o', color='r', label="SPRZEDAŻ" if crossover == self.cross_from_top[0] else "")
        plt.xlabel("Data")
        plt.ylabel("Cena zamknięcia")
        plt.title("PKN Orlen - Ceny zamknięcia")
        plt.legend()
        plt.grid()
        plt.xticks(rotation=45)
        plt.savefig("wykres_cena_transakcja.png")

    def simulation(self) -> None:
        actions: float = 1_000.0
        actions_values: float = self.instrument.values_of_close[0]
        cash_value: float = 0.0

        # Pozycie się niepełnych danych
        cross_from_top: list[int] = [it for it in self.cross_from_top if 26 <= it]
        cross_from_bottom: list[int] = [it for it in self.cross_from_bottom if 26 <= it]

        sell_it: int = 0
        buy_it: int = 0

        total_value: list[float] = []

        for i in range(0, len(self.instrument.values_of_close)):
            if buy_it < len(cross_from_bottom) and i == cross_from_bottom[buy_it]:
                actions_values = self.instrument.values_of_close[cross_from_bottom[buy_it]]
                actions += cash_value / actions_values
                cash_value = 0.0
                buy_it += 1
            if sell_it < len(cross_from_top) and i == cross_from_top[sell_it]:
                actions_values = self.instrument.values_of_close[cross_from_top[sell_it]]
                cash_value += actions_values * actions
                actions = 0.0
                sell_it += 1

            total_value.append(actions * self.instrument.values_of_close[i] + cash_value)

        plt.figure(figsize=(10, 5))
    
        #plt.plot(self.instrument.dates[:len(total_value)], total_value, marker='', color='b', linestyle='-', label="Całkowita wartość aktywów")
        plt.plot(self.instrument.dates, total_value, marker='', color='b', linestyle='-', label="Całkowita wartość aktywów")
        plt.xlabel("Data")
        plt.ylabel("Wartość")
        plt.title("Wartość aktywów, wartość akcji i gotówka w czasie")
        plt.legend()
        plt.grid()
    
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig("simulation_all.png")

        print("Start ", 1_000.0 * self.instrument.values_of_close[0], "Stop ", total_value[-1], "Różnica ", total_value[-1] - 1_000.0 * self.instrument.values_of_close[0])
    
    def plot_instrument(self) -> None:
        plt.figure(figsize=(10, 5))
        plt.plot(self.instrument.dates, self.instrument.values_of_close, linestyle='-', color='b', label="Zamknięcie")
        for crossover in self.cross_from_bottom:
            plt.plot(self.instrument.dates[crossover], self.instrument.values_of_close[crossover], marker='o', color='g', label="KUPNO" if crossover == self.cross_from_bottom[0] else "")
        for crossover in self.cross_from_top:
            plt.plot(self.instrument.dates[crossover], self.instrument.values_of_close[crossover], marker='o', color='r', label="SPRZEDAŻ" if crossover == self.cross_from_top[0] else "")
        plt.xlabel("Data")
        plt.ylabel("Cena zamknięcia")
        plt.title("PKN Orlen - Analiza cen zamknięcia")
        plt.legend()
        plt.grid()
        plt.xticks(rotation=45)
        plt.savefig("wykres_cena_transakcja.png")

    def plot_within(self, start : int, stop : int, buy: int, sell: int) -> None:
        cross_from_top: list[int] = [it for it in self.cross_from_top if start <= it and it <= stop]
        cross_from_bottom: list[int] = [it for it in self.cross_from_bottom if start <= it and it <= stop]

        plt.figure(figsize=(10, 5))
        plt.plot(self.instrument.dates[start:stop], self.instrument.values_of_close[start:stop], linestyle='-', color='b', label="Zamknięcie")
        for crossover in cross_from_bottom:
            plt.plot(self.instrument.dates[crossover], self.instrument.values_of_close[crossover], marker='o', color='g', label="SYGNAŁ KUPNA" if crossover == cross_from_bottom[0] else "")
        for crossover in cross_from_top:
            plt.plot(self.instrument.dates[crossover], self.instrument.values_of_close[crossover], marker='o', color='r', label="SYGNAŁ SPRZEDAŻY" if crossover == cross_from_top[0] else "")

        plt.plot(self.instrument.dates[cross_from_bottom[buy]], self.instrument.values_of_close[cross_from_bottom[buy]], marker='>', markersize=10, color='g', label="KUPNO")
        plt.plot(self.instrument.dates[cross_from_top[sell]], self.instrument.values_of_close[cross_from_top[sell]], marker='>', markersize = 10, color='r', label="SPRZEDAŻ")

        plt.xlabel("Data")
        plt.ylabel("Cena zamknięcia")
        plt.title("PKN Orlen - Analiza transakcji")
        plt.legend()
        plt.grid()
        plt.xticks(rotation=45)
        plt.savefig("wykres_" + str(start) + "_" + str(stop) + ".png")

        print(start, "-", stop, " Kupno: ", self.instrument.values_of_close[cross_from_bottom[buy]], "Sprzedaż: ", self.instrument.values_of_close[cross_from_top[sell]], "Zysk: ", self.instrument.values_of_close[cross_from_top[sell]] - self.instrument.values_of_close[cross_from_bottom[buy]])

    def simulation_with_sell_protect(self) -> None:
        actions: float = 1_000.0
        actions_values: float = self.instrument.values_of_close[0]
        cash_value: float = 0.0

        # Pozycie się niepełnych danych
        cross_from_top: list[int] = [it for it in self.cross_from_top if 26 <= it]
        cross_from_bottom: list[int] = [it for it in self.cross_from_bottom if 26 <= it]

        sell_it: int = 0
        buy_it: int = 0

        total_value: list[float] = []

        last_buy : float = self.instrument.values_of_close[0]

        for i in range(0, len(self.instrument.values_of_close)):
            if buy_it < len(cross_from_bottom) and i == cross_from_bottom[buy_it]:
                actions_values = self.instrument.values_of_close[cross_from_bottom[buy_it]]
                actions += cash_value / actions_values
                cash_value = 0.0
                last_buy = actions_values
                buy_it += 1
            if sell_it < len(cross_from_top) and i == cross_from_top[sell_it]:
                actions_values = self.instrument.values_of_close[cross_from_top[sell_it]]
                if last_buy < actions_values:    
                    cash_value += actions_values * actions
                    actions = 0.0
                sell_it += 1

            total_value.append(actions * self.instrument.values_of_close[i] + cash_value)

        plt.figure(figsize=(10, 5))
    
        plt.plot(self.instrument.dates, total_value, marker='', color='b', linestyle='-', label="Całkowita wartość aktywów")
        plt.xlabel("Data")
        plt.ylabel("Wartość")
        plt.title("Wartość aktywów, wartość akcji i gotówka w czasie")
        plt.legend()
        plt.grid()
    
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig("simulation_prot.png")

        print("Start ", 1_000.0 * self.instrument.values_of_close[0], "Stop ", total_value[-1], "Różnica ", total_value[-1] - 1_000.0 * self.instrument.values_of_close[0])

    def simulation_with_buy_protect(self) -> None:
        actions: float = 1_000.0
        actions_values: float = self.instrument.values_of_close[0]
        cash_value: float = 0.0

        # Pozycie się niepełnych danych
        cross_from_top: list[int] = [it for it in self.cross_from_top if 26 <= it]
        cross_from_bottom: list[int] = [it for it in self.cross_from_bottom if 26 <= it]

        sell_it: int = 0
        buy_it: int = 0

        total_value: list[float] = []

        last_sell : float = 0.0
        last_buy : float = self.instrument.values_of_close[0]

        for i in range(0, len(self.instrument.values_of_close)):
            if buy_it < len(cross_from_bottom) and i == cross_from_bottom[buy_it]:
                actions_values = self.instrument.values_of_close[cross_from_bottom[buy_it]]
                if actions_values < last_sell:
                    actions += cash_value / actions_values
                    cash_value = 0.0
                    last_buy = actions_values
                buy_it += 1
            if sell_it < len(cross_from_top) and i == cross_from_top[sell_it]:
                actions_values = self.instrument.values_of_close[cross_from_top[sell_it]]
                if last_buy < actions_values:    
                    cash_value += actions_values * actions
                    actions = 0.0
                    last_sell = actions_values
                sell_it += 1

            total_value.append(actions * self.instrument.values_of_close[i] + cash_value)

        plt.figure(figsize=(10, 5))
    
        plt.plot(self.instrument.dates, total_value, marker='', color='b', linestyle='-', label="Całkowita wartość aktywów")
        plt.xlabel("Data")
        plt.ylabel("Wartość")
        plt.title("Wartość aktywów, wartość akcji i gotówka w czasie")
        plt.legend()
        plt.grid()
    
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig("simulation_prot_buy.png")

        print("Start ", 1_000.0 * self.instrument.values_of_close[0], "Stop ", total_value[-1], "Różnica ", total_value[-1] - 1_000.0 * self.instrument.values_of_close[0])

def main() -> None:
    pkn_orlen : Instrument = Instrument()
    pkn_orlen.read("pkn_d.csv")
    pkn_orlen.plot()

    analyzer : Analyzer = Analyzer(pkn_orlen, 12, 26, 9)
    analyzer.plot_macd()
    analyzer.plot_signal()
    analyzer.plot_macd_signal()
    analyzer.plot_instrument()
    analyzer.plot_within(128, 250, 0, 1)
    analyzer.plot_within(700, 800, 0, 2)
    analyzer.simulation()
    analyzer.simulation_with_sell_protect()
    analyzer.simulation_with_buy_protect()

main()
