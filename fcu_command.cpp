#include <ros/ros.h>
#include <stdio.h>
#include <unistd.h>
#include <termios.h>
#include <string>
#include <iostream>
#include <std_msgs/Int16.h>

static std_msgs::Int16 cmd;
static bool armed = false;

// 非阻塞键盘
char getKey()
{
    char buf = 0;
    struct termios old = {0};

    if (tcgetattr(STDIN_FILENO, &old) < 0)
        perror("tcgetattr");

    old.c_lflag &= ~(ICANON | ECHO);
    old.c_cc[VMIN] = 0;
    old.c_cc[VTIME] = 1;

    if (tcsetattr(STDIN_FILENO, TCSANOW, &old) < 0)
        perror("tcsetattr");

    read(STDIN_FILENO, &buf, 1);

    old.c_lflag |= (ICANON | ECHO);
    tcsetattr(STDIN_FILENO, TCSADRAIN, &old);

    return buf;
}

int main(int argc, char **argv)
{
    ros::init(argc, argv, "fcu_command");
    ros::NodeHandle nh;

    ros::Publisher command =
        nh.advertise<std_msgs::Int16>("/fcu_bridge/command", 100);

    ros::Rate rate(10);

    std::cout << "=============================\n";
    std::cout << "t: 起飞 + 进入轨迹模式\n";
    std::cout << "l: 降落\n";
    std::cout << "a: 解锁\n";
    std::cout << "d: 锁定\n";
    std::cout << "s: 停止轨迹\n";
    std::cout << "=============================\n";

    while (ros::ok())
    {
        char c = getKey();

        if (c == 0)
        {
            ros::spinOnce();
            rate.sleep();
            continue;
        }

        switch (c)
        {
        case 'a':
            std::cout << "解锁\n";
            cmd.data = 1;
            command.publish(cmd);
            break;

        case 'd':
            std::cout << "锁定\n";
            cmd.data = 2;
            command.publish(cmd);
            break;

        case 't':
            std::cout << "起飞 + 进入轨迹模式\n";

            // 1. 起飞
            cmd.data = 3;
            command.publish(cmd);
            usleep(500000);

            // 2. ⭐关键：进入轨迹模式（新增）
            cmd.data = 5;
            command.publish(cmd);

            armed = true;
            break;

        case 'l':
            std::cout << "降落\n";
            cmd.data = 4;
            command.publish(cmd);
            break;

        case 's':
            std::cout << "停止轨迹\n";
            cmd.data = 6;
            command.publish(cmd);
            break;

        default:
            break;
        }

        ros::spinOnce();
        rate.sleep();
    }

    return 0;
}
