import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';

export class Component implements OnInit {
    constructor(public service: Service) { }

    public password: string = '';

    public async ngOnInit() {
        await this.service.init();
        let { code, data } = await wiz.call("check");
        if (code == 200 && data.role == 'admin') {
            this.service.href("/admin");
            return;
        }
    }

    public async alert(message: string, status: string = 'error') {
        return await this.service.modal.show({
            title: "",
            message: message,
            cancel: false,
            actionBtn: status,
            action: '확인',
            status: status
        });
    }

    public async login() {
        if (!this.password) {
            await this.alert("비밀번호를 입력해주세요.");
            return;
        }

        let { code, data } = await wiz.call("login", { password: this.password });

        if (code == 200) {
            location.href = "/admin";
        } else {
            await this.alert(data.message || "비밀번호가 올바르지 않습니다.", 'error');
            this.password = '';
            await this.service.render();
        }
    }
}
