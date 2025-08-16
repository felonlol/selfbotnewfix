def sql_banner():
     return MainColor2(r"""
                                                                                                              ^                      
                                                                                                            J@@M                     
                                                                                                ^         @@@@^                   
                                                                                            ;@@@>         J@@@                   
                                                                                             ;@@@J      ;j j@@@}                 
                                                                                              ^@@@O  ^J@@@@^;@@@}                
                                                                                         >@@@; @@@@^;@@@@@> ;@@@O               
                                                                                     >j _@@@@j p@@@^;@|      @@@>              
                                                                                  }@@@@  @@@@j J@@@>                          
                                                                             ^a@@ _@@@@;_@@@@a }@@@>                         
                                                                         ^} v@@@@^;@@@@@@@@@@@ >@@@v                        
                                                                      |@@@@ ^@@@@J@@@@@@@@@@@@;^@@@J                       
                                                                  J@M }@@@@ _@@@@@@@@@@@@@@j    @@j                       
                                                              ; v@@@@ >@@@@@@@@@@@@@@@@j                                 
                                                          ^@@@@ ;@@@@v@@@@@@@@@@@@@j^                                   
                                                          a@@@@@ >@@@@@@@@@@@@@@a                                       
                                                          |@@@@@@@@@@@@@@@@@@J                                          
                                                        |a ;@@@@@@@@@@@@@@a;                                            
                                                      @@@@ ;@@@@@@@@@@@;                                               
                                                     |@@@@@> @@@@@@@>                                                  
                                                 }@@@pO@MJ   >pp_                                                     
                                             ;@@@a                                                                   
                                         ;@@@p;                                                                    
                                     >p@@M>                                                                       
                                    }@@>                                                                           
""")
"""
This module contains utility functions for console styling.
"""
import sys
import time
import os
from colorama import Fore, Style as ColoramaStyle

# Windows-specific import for instant key press detection
if os.name == 'nt':
    import msvcrt
else:
    import termios
    import tty

class Style:
    """A class for console styling and utility functions."""
    # Using Colorama for cross-platform compatibility
    class Color:
        RED = Fore.RED
        GREEN = Fore.GREEN
        BLUE = Fore.BLUE
        CYAN = Fore.CYAN
        WHITE = Fore.WHITE
        BRIGHT_BLACK = Fore.LIGHTBLACK_EX # Dim gray
        RESET = ColoramaStyle.RESET_ALL

    @staticmethod
    def print_typed(text: str, color: str = None, speed: float = 0.02):
        """Prints text to the console with a typing effect."""
        if color is None:
            color = Style.Color.WHITE
        for char in text:
            sys.stdout.write(color + char)
            sys.stdout.flush()
            time.sleep(speed)
        print(Style.Color.RESET)

    @staticmethod
    def print_info(message: str):
        """Prints an informational message with typing effect."""
        status_part = f"[{Style.Color.CYAN}STATUS{Style.Color.RESET}] [{time.strftime('%H:%M')}] "
        print(status_part, end="")
        Style.print_typed(message, Style.Color.WHITE, 0.008)

    @staticmethod
    def print_scanning(message: str):
        """Prints a scanning message with typing effect."""
        status_part = f"[{Style.Color.BRIGHT_BLACK}SCANNING{Style.Color.RESET}] [{time.strftime('%H:%M')}] "
        print(status_part, end="")
        Style.print_typed(message, Style.Color.BRIGHT_BLACK, 0.008)

    @staticmethod
    def print_ok(message: str):
        """Prints an OK status message with typing effect."""
        status_part = f"[{Style.Color.BLUE}OK{Style.Color.RESET}] [{time.strftime('%H:%M')}] "
        print(status_part, end="")
        Style.print_typed(message, Style.Color.WHITE, 0.008)
        
    @staticmethod
    def print_success(message: str):
        """Prints a success message with typing effect."""
        status_part = f"[{Style.Color.GREEN}SUCCESS{Style.Color.RESET}] [{time.strftime('%H:%M')}] "
        print(status_part, end="")
        Style.print_typed(message, Style.Color.WHITE, 0.008)

    @staticmethod
    def print_error(message: str):
        """Prints an error message with typing effect."""
        status_part = f"[{Style.Color.RED}ERROR{Style.Color.RESET}] [{time.strftime('%H:%M')}] "
        print(status_part, end="")
        Style.print_typed(message, Style.Color.RED, 0.008)

    @staticmethod
    def print_warning(message: str):
        """Prints a warning message with typing effect."""
        from colorama import Fore
        status_part = f"[{Fore.YELLOW}WARNING{Style.Color.RESET}] [{time.strftime('%H:%M')}] "
        print(status_part, end="")
        Style.print_typed(message, Fore.YELLOW, 0.008)

    @staticmethod
    def print_input_prompt(prompt: str) -> str:
        """Prompts the user for input with typing effect."""
        # Print the prompt instantly without delays
        sys.stdout.write(f"{Style.Color.WHITE}{prompt}")
        sys.stdout.flush()
        
        # Get input
        response = input(f"{Style.Color.RESET}")
        return response

    @staticmethod
    def wait_for_key():
        """Wait for any key press without requiring Enter (instant detection)."""
        if os.name == 'nt':  # Windows
            msvcrt.getch()
        else:  # Unix/Linux/Mac
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(fd)
                sys.stdin.read(1)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

    @staticmethod
    def set_title(title: str):
        """Sets the console window title (cross-platform)."""
        import os
        import platform
        
        if platform.system() == 'Windows':
            os.system(f"title {title}")
        elif platform.system() == 'Darwin':  # Mac
            # On Mac, we can use ANSI escape sequences for terminal title
            print(f"\033]0;{title}\007", end='')
        elif platform.system() == 'Linux':
            # On Linux, similar ANSI escape sequences
            print(f"\033]0;{title}\007", end='')

    @staticmethod
    def progress_bar(duration: float, text: str):
        """Displays a progress bar for a given duration."""
        bar_length = 30
        start_time = time.time()
        while True:
            elapsed = time.time() - start_time
            if elapsed >= duration:
                break
            
            percent = (elapsed / duration) * 100
            
            filled_len = int(bar_length * percent / 100)
            
            bar = f"{Style.Color.GREEN}{'━' * filled_len}{Style.Color.BRIGHT_BLACK}{'━' * (bar_length - filled_len)}"
            
            percent_text = f" {percent:.1f}% "
            
            full_line = f"\r{Style.Color.WHITE}{text}[{bar}{Style.Color.RESET}] {percent_text}"
            sys.stdout.write(full_line)
            sys.stdout.flush()
            time.sleep(0.1)
        
        final_bar = f"{Style.Color.GREEN}{'━' * bar_length}"
        final_line = f"\r{Style.Color.WHITE}{text}[{final_bar}{Style.Color.RESET}] 100.0% "
        sys.stdout.write(final_line)
        print()

    @staticmethod
    def clear_screen():
        """Clears the console screen (cross-platform)."""
        import os
        import platform
        
        if platform.system() == 'Windows':
            os.system('cls')
        else:
            os.system('clear')

    @staticmethod
    def main_color_gradient(text):
        """Apply gradient coloring to text similar to MainColor2."""
        start_color = (168, 5, 5)  
        end_color = (255, 118, 118)
        num_steps = 9

        colors = []
        for i in range(num_steps):
            r = start_color[0] + (end_color[0] - start_color[0]) * i // (num_steps - 1)
            g = start_color[1] + (end_color[1] - start_color[1]) * i // (num_steps - 1)
            b = start_color[2] + (end_color[2] - start_color[2]) * i // (num_steps - 1)
            colors.append((r, g, b))
        
        colors += list(reversed(colors[:-1]))  
        
        def text_color(r, g, b):
            return f"\033[38;2;{r};{g};{b}m"
           
        lines = text.split('\n')
        num_colors = len(colors)
        
        result = []
        for i, line in enumerate(lines):
            for j, char in enumerate(line):
                color_index = (i + j) % num_colors
                color = colors[color_index]
                result.append(text_color(*color) + char + "\033[0m")
            
            if i < len(lines) - 1:
                result.append('\n')
        
        return ''.join(result)

    @staticmethod
    def display_osint_banner():
        """Display the OSINT banner line by line with gradient colors."""
        osint_banner = r"""  

.                                         ...:----:...                                              
                                     .:=#@@@@@@@@@@@@@@%*-..                                        
                                  .:#@@@@@@@%#*****#%@@@@@@@+..                                     
                               ..-@@@@@%-...... ........+@@@@@@..                                   
                               :%@@@@=..   .#@@@@@@@@#=....+@@@@*.                                  
                             .+@@@@=.      .*@@@%@@@@@@@@=...*@@@@:.                                
                            .#@@@%.                 .=@@@@@=. .@@@@-.                               
                           .=@@@#.                    .:%@@@*. -@@@%:.                              
                           .%@@@-                       .*@@*. .+@@@=.                              
                           :@@@#.                              .-@@@#.                              
                           -@@@#                                :%@@@.                              
                           :@@@#.                              .-@@@#.                              
                           .%@@@-.                             .+@@@=.                              
                           .+@@@#.                             -@@@%:.                              
                            .*@@@%.                          .:@@@@-.                               
                             .+@@@@=..                     ..*@@@@:.                                
                               :%@@@@-..                ...+@@@@*.                                  
                               ..-@@@@@%=...         ...*@@@@@@@@#.                                 
                                  .:*@@@@@@@%*++++**@@@@@@@@=:*@@@@#:.                              
                                     ..=%@@@@@@@@@@@@@@%#-.   ..*@@@@%:.                            
                                        .....:::::::....       ...+@@@@%:                           
                                                                  ..+@@@@%-.                        
                                                                    ..=@@@@%-.                      
                                                                      ..=@@@@@=.                    
                                                                         .=%@@@@=.                  
                                                                          ..-%@@@-.                 
                                                                             ....
"""
        
        lines = osint_banner.strip().split('\n')
        for line in lines:
            colored_line = Style.main_color_gradient(line)
            print(colored_line)
            time.sleep(0.02)  # FASTER: Reduced delay for quicker banner display

    @staticmethod
    def display_dox_banner():
        """Display the DOX banner line by line with gradient colors."""
        dox_banner = r"""    

.                 .:+*#%%#####*++++-.             
                :#%%*+*+-.....                    
             .=%%+++:..                           
           .=%#++=.                               
          -%%+++.                                 
      .  =%%++-          ....                     
      #%+#%++=.        .:#%%%*:                   
      :#@%#+=          :*+:-*%#:                  
       .*@@#.         .-%*::-%%#.                 
        .-%@@%-.      .=%%--%%%-                  
          .:--=*+-:.:-#%%%%%%%%*.                      ██████╗   ██████╗  ██╗  ██╗ 
               .:-*#%%%%%%%%%%%%%-                     ██╔══██╗ ██╔═══██╗ ╚██╗██╔╝
                  .+%%%*+*%%%%%%%%+...                 ██║  ██║ ██║   ██║  ╚███╔╝ 
                  .+%@@%%%%*#%%%%%%%%%*-.              ██║  ██║ ██║   ██║  ██╔██╗
                   .*%@%%%%%%%%%%%%%%%%%#-.            ██████╔╝ ╚██████╔╝ ██╔╝ ██╗
                   .*%%%%%%%%%%%+#%%%%%%%%%*-.         ╚═════╝   ╚═════╝  ╚═╝  ╚═╝
                  .=%%%%%%%%%%%%@%*%%%%%####=-==  
                  :*%%%%%%%%%%%%%%%*#%%%%#+=-==+  
                 .+=*%#%%%%%%%%%%%%%**%%#+**+-:-  
                .-=::*-%%%%%%%%%%%%###*-*%###+:   
                ...:..%%%%%%%%%%%%%%#:=*+-:.      
                     *%%%%%%%%%%%%%%%%.           
                    :#%%%%%%%%%%%%%%%%+           
                   .*%%%%%%%%%%%%%%%%%#.          
                  .=%%%%%%%%%%%%%%%%%%#:          
                  .+%%%%%%%%%%%%%%%%%%%*.         
                    :+*#%%%@%%%%%%%%%%%%#:.       
                      ..:==+*#%#*=-:.:-+***:.
"""
        
        lines = dox_banner.strip().split('\n')
        for line in lines:
            colored_line = Style.main_color_gradient(line)
            print(colored_line)
            time.sleep(0.02)  # FASTER: Reduced delay for quicker banner display

    @staticmethod
    def display_discord_banner():
        """Display the Discord banner line by line with gradient colors."""
        print()  # Invisible print for alignment spacing
        discord_banner = r""".                                          @@@@                      @%@@                                      
                                       @@@@@@@@@@@@               @@@@@@@@@@%                               
                                  @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@                          
                                 @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@%                         
                                %@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@                        
                               @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@                       
                              @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@                      
                             @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@                     
                            @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@%                    
                           @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@                   
                          %@@@@@@@@@@@@@@@@@@    @@@@@@@@@@@@@@@@@@    @@@@@@@@@@@@@@@@@@%                  
                          %@@@@@@@@@@@@@@@@        %@@@@@@@@@@@%@        @@@@@@@@@@@@@@@@@                  
                          %@@@@@@@@@@@@@@@          @@@@@@@@@@@@          @@@@@@@@@@@@@@@%                  
                         %@@@@@@@@@@@@@@@@          @@@@@@@@@@@%          %@@@@@@@@@@@@@@@@                 
                         @@@@@@@@@@@@@@@@@%         @@@@@@@@@@@%         %@@@@@@@@@@@@@@@@@                 
                         @@@@@@@@@@@@@@@@@@@      %@@@@@@@@@@@@@@@      @@@@@@@@@@@@@@@@@@%                 
                         %@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@%                 
                         @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@%                 
                         @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@                 
                         @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@%                 
                           @%@@@@@@@@@@@@@%@@   @@@@%@@@@@@@@@%%%@%@@  @@@@@@@@@@@@@@@@@@                   
                              @@%@@@@@@@@@@@@@                        @%@@@@@@@@@@@%@@                      
                                   @%@@@@@@@                            @@@@@@%%@                           
                                         @@                              @@                           
"""
        
        lines = discord_banner.strip().split('\n')
        for line in lines:
            colored_line = Style.main_color_gradient(line)
            print(colored_line)
            time.sleep(0.02)  # FASTER: Reduced delay for quicker banner display

    @staticmethod
    def display_selfbot_banner():
        """Display the Discord Selfbot startup banner with gradient colors and animation."""
        selfbot_banner = r""".   .___.__                              .___               .__   ________.           __   
  __| _/|__| ______ ____  ___________  __| _/   ______ ____ |  |_/ ____\_ |__   _____/  |_ 
 / __ | |  |/  ___// ___\/  _ \_  __ \/ __ |   /  ___// __ \|  |\   __\ | __ \ /  _ \   __\
/ /_/ | |  |\___ \\  \__(  <_> )  | \/ /_/ |   \___ \\  ___/|  |_|  |   | \_\ (  <_> )  |  
\____ | |__/____  >\___  >____/|__|  \____ |  /____  >\___  >____/__|   |___  /\____/|__|  
     \/         \/     \/                 \/       \/     \/                \/             """
        
        lines = selfbot_banner.strip().split('\n')
        for line in lines:
            colored_line = Style.main_color_gradient(line)
            print(colored_line)
            time.sleep(0.02)  # FASTER: Reduced delay for quicker banner display

    @staticmethod
    def display_command_grid():
        """Display RedTiger-style command menu with organized categories."""
        Style.clear_screen()
        
        # RedTiger-style banner
        red = Style.Color.RED
        white = Style.Color.WHITE
        reset = Style.Color.RESET
        
        # Display main title banner
        title_banner = f"""                                                                                      
▓█████▄  ██▓  ██████  ▄████▄   ▒█████   ██▀███  ▓█████▄         ██████ ▓█████  ██▓      █████▒▄▄▄▄    ▒█████  ▄▄▄█████▓
▒██▀ ██▌▓██▒▒██    ▒ ▒██▀ ▀█  ▒██▒  ██▒▓██ ▒ ██▒▒██▀ ██▌      ▒██    ▒ ▓█   ▀ ▓██▒    ▓██   ▒▓█████▄ ▒██▒  ██▒▓  ██▒ ▓▒
░██   █▌▒██▒░ ▓██▄   ▒▓█    ▄ ▒██░  ██▒▓██ ░▄█ ▒░██   █▌      ░ ▓██▄   ▒███   ▒██░    ▒████ ░▒██▒ ▄██▒██░  ██▒▒ ▓██░ ▒░
░▓█▄   ▌░██░  ▒   ██▒▒▓▓▄ ▄██▒▒██   ██░▒██▀▀█▄  ░▓█▄   ▌        ▒   ██▒▒▓█  ▄ ▒██░    ░▓█▒   ▒██░█▀  ▒██   ██░░ ▓██▓ ░ 
░▒████▓ ░██░▒██████▒▒▒ ▓███▀ ░░ ████▓▒░░██▓ ▒██▒░▒████▓       ▒██████▒ ░▒████▒░██████▒░▒█░   ░▓█  ▀█▓░ ████▓▒░  ▒██▒ ░ 
   ▓  ▒  ▓     ▓  ▒       ▒   ░     ▒  ░  ▓   ▓    ▓          ▒  ▓      ░ ▒       ▓  ░   ░    ▒▓███▀▒  ▒   ▒    ▒ ░    """
        
        # Print banner line by line for that RedTiger effect with red gradient
        lines = title_banner.strip().split('\n')
        for line in lines:
            colored_line = Style.main_color_gradient(line)
            print(colored_line)
            time.sleep(0.02)
        
        # Print the "Made by" text without gradient
        print(f"{white}                                              Made by @visual_studio_{reset}")
        
        print()
        
        # Define commands with RedTiger-style formatting
        commands = {
            "01": "info",
            "02": "userinfo", 
            "03": "serverinfo",
            "04": "robloxinfo",
            "05": "pfp",
            "06": "changedm",
            "07": "purge",
            "08": "repeat",
            "09": "mention",
            "10": "autoleavegc",
            "11": "autoreply", 
            "12": "autoreadd",
            "13": "autoreact",
            "14": "react"
        }
        
        command_descriptions = {
            "01": "info".ljust(30)[:30].replace("-", " "),
            "02": "userinfo".ljust(30)[:30].replace("-", " "),
            "03": "serverinfo".ljust(30)[:30].replace("-", " "),
            "04": "robloxinfo".ljust(30)[:30].replace("-", " "),
            "05": "pfp".ljust(30)[:30].replace("-", " "),
            "06": "changedm".ljust(30)[:30].replace("-", " "),
            "07": "purge".ljust(30)[:30].replace("-", " "),
            "08": "repeat".ljust(30)[:30].replace("-", " "),
            "09": "mention".ljust(30)[:30].replace("-", " "),
            "10": "autoleavegc".ljust(30)[:30].replace("-", " "),
            "11": "autoreply".ljust(30)[:30].replace("-", " "),
            "12": "autoreadd".ljust(30)[:30].replace("-", " "),
            "13": "autoreact".ljust(30)[:30].replace("-", " "),
            "14": "react".ljust(30)[:30].replace("-", " ")
        }
        
        # Format options with RedTiger-style brackets
        option_01_txt = f"{red}[{white}01{red}]{white} " + command_descriptions["01"]
        option_02_txt = f"{red}[{white}02{red}]{white} " + command_descriptions["02"]
        option_03_txt = f"{red}[{white}03{red}]{white} " + command_descriptions["03"]
        option_04_txt = f"{red}[{white}04{red}]{white} " + command_descriptions["04"]
        option_05_txt = f"{red}[{white}05{red}]{white} " + command_descriptions["05"]
        option_06_txt = f"{red}[{white}06{red}]{white} " + command_descriptions["06"]
        option_07_txt = f"{red}[{white}07{red}]{white} " + command_descriptions["07"]
        option_08_txt = f"{red}[{white}08{red}]{white} " + command_descriptions["08"]
        option_09_txt = f"{red}[{white}09{red}]{white} " + command_descriptions["09"]
        option_10_txt = f"{red}[{white}10{red}]{white} " + command_descriptions["10"]
        option_11_txt = f"{red}[{white}11{red}]{white} " + command_descriptions["11"]
        option_12_txt = f"{red}[{white}12{red}]{white} " + command_descriptions["12"]
        option_13_txt = f"{red}[{white}13{red}]{white} " + command_descriptions["13"]
        option_14_txt = f"{red}[{white}14{red}]{white} " + command_descriptions["14"]
        
        # Build RedTiger-style menu layout with ASCII art
        menu = f"""  ┌─ {red}[{white}I{red}]{white} Info                                                                                                {red}[{white}N{red}]{white} Next ─┐
├─ {red}[{white}E{red}]{white} Exit ┌─────────────────┐                        ┌────────┐                           ┌───────────┐            │
└─┬─────────┤   Information   ├─────────┬──────────────┤  Auto  ├──────────────┬────────────┤  Discord  ├────────────┘
  │         └─────────────────┘         │              └────────┘              │            └───────────┘
  ├─ {option_01_txt}├─ {option_10_txt} ├─ {option_05_txt}
  ├─ {option_02_txt}├─ {option_11_txt} ├─ {option_06_txt}
  ├─ {option_03_txt}├─ {option_12_txt} ├─ {option_07_txt}
  └─ {option_04_txt}└─ {option_13_txt} ├─ {option_08_txt}
                                                                               ├─ {option_09_txt}
                                                                               └─ {option_14_txt}

"""
        
        # Print the menu line by line with fast animation
        menu_lines = menu.strip().split('\n')
        for line in menu_lines:
            print(line)
            time.sleep(0.03)  # Fast line-by-line animation
        
        # Add spacing before command prompt
        print()
        print()
        
        # RedTiger-style command prompt
        import os
        import getpass
        username = getpass.getuser()
        
        # Get command input with RedTiger-style prompt
        prompt = f""" ┌──({white}{username}@discordbot)─{red}[{white}~/discord/commands]
 └─{white}$ {reset}"""
        
        print(prompt, end='')
        choice = input().strip()
        
        # Handle the choice
        if choice.lower() in ['e', 'exit', 'quit']:
            return 'exit'
        elif choice.lower() in ['n', 'next']:
            return Style.display_cyber_security_grid()
        elif choice.lower() in ['i', 'info']:
            return 'info'
        elif choice in commands:
            return f"/{commands[choice]}"
        elif choice.zfill(2) in commands:  # Handle single digit numbers
            return f"/{commands[choice.zfill(2)]}"
        else:
            Style.print_error("Invalid choice! Please try again.")
            time.sleep(1)
            return Style.display_command_grid()  # Recursive call to show menu again

    @staticmethod
    def display_cyber_security_grid():
        """Display RedTiger-style cyber security tools menu."""
        Style.clear_screen()
        
        # RedTiger-style banner
        red = Style.Color.RED
        white = Style.Color.WHITE
        reset = Style.Color.RESET
        
        # Display cyber security title banner
        title_banner = f"""                                                                                      
                     ██████╗██╗   ██╗██████╗ ███████╗██████╗     ███████╗███████╗ ██████╗
                    ██╔════╝╚██╗ ██╔╝██╔══██╗██╔════╝██╔══██╗    ██╔════╝██╔════╝██╔════╝
                    ██║      ╚████╔╝ ██████╔╝█████╗  ██████╔╝    ███████╗█████╗  ██║     
                    ██║       ╚██╔╝  ██╔══██╗██╔══╝  ██╔══██╗    ╚════██║██╔══╝  ██║     
                    ╚██████╗   ██║   ██████╔╝███████╗██║  ██║    ███████║███████╗╚██████╗
                     ╚═════╝   ╚═╝   ╚═════╝ ╚══════╝╚═╝  ╚═╝    ╚══════╝╚══════╝ ╚═════╝"""
        
        # Print banner line by line for that RedTiger effect with red gradient
        lines = title_banner.strip().split('\n')
        for line in lines:
            colored_line = Style.main_color_gradient(line)
            print(colored_line)
            time.sleep(0.02)
        
        # Print the "Made by" text without gradient
        print(f"{white}                                              Made by @visual_studio_{reset}")
        
        print()
        
        # Define cyber security tools with RedTiger-style formatting
        cyber_commands = {
            "01": "nmap",
            "02": "sqlmap", 
            "03": "metasploit",
            "04": "burpsuite",
            "05": "wireshark",
            "06": "hashcat",
            "07": "johntheripper",
            "08": "aircrack",
            "09": "nikto",
            "10": "dirb",
            "11": "gobuster",
            "12": "hydra", 
            "13": "nessus",
            "14": "openvas",
            "15": "malwarebytes",
            "16": "volatility"
        }
        
        cyber_descriptions = {
            "01": "nmap".ljust(30)[:30].replace("-", " "),
            "02": "sqlmap".ljust(30)[:30].replace("-", " "),
            "03": "metasploit".ljust(30)[:30].replace("-", " "),
            "04": "burpsuite".ljust(30)[:30].replace("-", " "),
            "05": "wireshark".ljust(30)[:30].replace("-", " "),
            "06": "hashcat".ljust(30)[:30].replace("-", " "),
            "07": "johntheripper".ljust(30)[:30].replace("-", " "),
            "08": "aircrack".ljust(30)[:30].replace("-", " "),
            "09": "nikto".ljust(30)[:30].replace("-", " "),
            "10": "dirb".ljust(30)[:30].replace("-", " "),
            "11": "gobuster".ljust(30)[:30].replace("-", " "),
            "12": "hydra".ljust(30)[:30].replace("-", " "),
            "13": "nessus".ljust(30)[:30].replace("-", " "),
            "14": "openvas".ljust(30)[:30].replace("-", " "),
            "15": "malwarebytes".ljust(30)[:30].replace("-", " "),
            "16": "volatility".ljust(30)[:30].replace("-", " ")
        }
        
        # Format options with RedTiger-style brackets
        option_01_txt = f"{red}[{white}01{red}]{white} " + cyber_descriptions["01"]
        option_02_txt = f"{red}[{white}02{red}]{white} " + cyber_descriptions["02"]
        option_03_txt = f"{red}[{white}03{red}]{white} " + cyber_descriptions["03"]
        option_04_txt = f"{red}[{white}04{red}]{white} " + cyber_descriptions["04"]
        option_05_txt = f"{red}[{white}05{red}]{white} " + cyber_descriptions["05"]
        option_06_txt = f"{red}[{white}06{red}]{white} " + cyber_descriptions["06"]
        option_07_txt = f"{red}[{white}07{red}]{white} " + cyber_descriptions["07"]
        option_08_txt = f"{red}[{white}08{red}]{white} " + cyber_descriptions["08"]
        option_09_txt = f"{red}[{white}09{red}]{white} " + cyber_descriptions["09"]
        option_10_txt = f"{red}[{white}10{red}]{white} " + cyber_descriptions["10"]
        option_11_txt = f"{red}[{white}11{red}]{white} " + cyber_descriptions["11"]
        option_12_txt = f"{red}[{white}12{red}]{white} " + cyber_descriptions["12"]
        option_13_txt = f"{red}[{white}13{red}]{white} " + cyber_descriptions["13"]
        option_14_txt = f"{red}[{white}14{red}]{white} " + cyber_descriptions["14"]
        option_15_txt = f"{red}[{white}15{red}]{white} " + cyber_descriptions["15"]
        option_16_txt = f"{red}[{white}16{red}]{white} " + cyber_descriptions["16"]
        
        # Build RedTiger-style cyber security menu layout with ASCII art
        cyber_menu = f"""┌─ {red}[{white}I{red}]{white} Info                                                                                                 {red}[{white}B{red}]{white} Back ─┐
├─ {red}[{white}E{red}]{white} Exit ┌─────────────────┐                        ┌───────┐                           ┌─────────────┐            │
└─┬─────────┤   Network Scan  ├─────────┬──────────────┤ OSINT ├──────────────┬────────────┤  Forensics  ├────────────┘
  │         └─────────────────┘         │              └───────┘              │            └─────────────┘
  ├─ {option_01_txt}├─ {option_03_txt}├─ {option_13_txt}
  ├─ {option_02_txt}├─ {option_04_txt}├─ {option_14_txt}
  ├─ {option_09_txt}├─ {option_06_txt}├─ {option_15_txt}
  ├─ {option_10_txt}├─ {option_07_txt}└─ {option_16_txt}
  ├─ {option_11_txt}├─ {option_08_txt}
  └─ {option_12_txt}└─ {option_05_txt}

"""
        
        # Print the cyber menu line by line with fast animation
        cyber_menu_lines = cyber_menu.strip().split('\n')
        for line in cyber_menu_lines:
            print(line)
            time.sleep(0.03)  # Fast line-by-line animation
        
        # Add spacing before command prompt
        print()
        print()
        
        # RedTiger-style command prompt
        import os
        import getpass
        username = getpass.getuser()
        
        # Get command input with RedTiger-style prompt
        prompt = f""" ┌──({white}{username}@cybersec)─{red}[{white}~/cyber/tools]
 └─{white}$ {reset}"""
        
        print(prompt, end='')
        choice = input().strip()
        
        # Handle the cyber security choice
        if choice.lower() in ['e', 'exit', 'quit']:
            return 'exit'
        elif choice.lower() in ['b', 'back']:
            return Style.display_command_grid()
        elif choice.lower() in ['i', 'info']:
            return 'info'
        elif choice in cyber_commands:
            Style.print_info(f"Cyber tool '{cyber_commands[choice]}' not implemented yet!")
            time.sleep(2)
            return Style.display_cyber_security_grid()
        elif choice.zfill(2) in cyber_commands:  # Handle single digit numbers
            Style.print_info(f"Cyber tool '{cyber_commands[choice.zfill(2)]}' not implemented yet!")
            time.sleep(2)
            return Style.display_cyber_security_grid()
        else:
            Style.print_error("Invalid choice! Please try again.")
            time.sleep(1)
            return Style.display_cyber_security_grid()  # Recursive call to show menu again

